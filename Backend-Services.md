# Backend Services

## Purpose

AEC Connect has no server of its own. Everything behind the app runs on Firebase (project aecap-560c5). This section explains each service, how it is set up, and how to deploy or change it.

| Service | What it does for AEC Connect |
| --- | --- |
| Authentication | Sign-up and log-in with a @uri.edu account |
| Firestore database | Stores users, courses, tutors, availability and reminders |
| Database security | Rules that decide who can read and write each collection |
| Cloud Functions | Scheduled and triggered code that runs without the app open |
| Remote Config | Settings the team can change without releasing a new app |
| A/B testing | Experiments built on Remote Config and Analytics |
| Metrics and Analytics | Event tracking (see also the Metrics section) |
| AI agent and App Check | Related-tutor suggestions and protection against misuse |
| Other services | Push notifications, Storage, Performance |

## Authentication

- Provider: Firebase Authentication.
- Sign-in methods: Email and Password, and Google sign-in. The "Sign in with URI SSO" button uses Google sign-in with the user's URI account.
- Rules in the app: the email must end in @uri.edu, the password needs at least 8 characters, and the two password fields must match.
- After sign-up: a document is created at users/{uid} with the email, display name, uid and created_time. The user then fills in ProfileSetup.
- When an account is deleted: the FlutterFlow function onUserDeleted deletes the matching users document.

### Identity Platform and authorized domains

Identity Platform was enabled on the project on December 8, 2026. It is needed for blocking functions, and it cannot be turned off again. Google sign-in is still enabled.

Google sign-in on the web only works from domains listed under Authentication, then Settings, then Authorized domains. The published app's domain was missing, so the SSO button failed with "This domain is not authorized for OAuth operations" ([#61](https://github.com/A-Teh/AEC-Connect/issues/61)). The list on December 8, 2026:

| Domain | Why it is there |
| --- | --- |
| a-e-c-direct-4n7onl.flutterflow.app | The published web app. Without it, Google sign-in fails there |
| aecap-560c5.firebaseapp.com, aecap-560c5.web.app | Firebase's own domains for the project |
| app.flutterflow.io | FlutterFlow editor |
| tm-prod.dreamflow.cloud | FlutterFlow Test Mode. Temporary: remove it when SSO testing is finished |
| localhost | Local development |

### Restricting accounts to @uri.edu (planned, [#61](https://github.com/A-Teh/AEC-Connect/issues/61))

The restriction is not in effect yet: on main, the @uri.edu check applies to the email forms only, not to Google sign-in. US 17 adds two things:

1. The SSO button signs out any account that does not end in @uri.edu and shows "Please use your @uri.edu account" (built on the FlutterFlow branch "US 17 - SSO", not merged).
2. A blocking Cloud Function, blockNonUriAccounts, rejects new accounts that are not @uri.edu (US 17, pending deploy).

To add or remove a sign-in method: Firebase console, then Build, then Authentication, then Sign-in method.

## Firestore database

The database holds the collections described in [Database Schema](https://github.com/A-Teh/AEC-Connect/wiki/Database-Schema): users, courses, tutors (with an availability sub-collection), shifts, scheduled_notifications and drop_in_analytics. Indexes are kept in firebase/firestore.indexes.json. The repository defines an index on tutors for competencies (array contains) plus name, and a fcm_tokens field override.

## Database security

Security rules are in firebase/firestore.rules and firebase/storage.rules.

> ⚠️ **Warning:** the live Firestore rules differ from the repository copy. The Firestore table and notes below describe the repository copy, not what is deployed. Do not deploy the repository's firestore.rules until the two have been reconciled.

| Collection | Read | Create | Update | Delete |
| --- | --- | --- | --- | --- |
| users/{uid} | Owner only | Owner only | Owner only | Owner only |
| courses | Anyone | Signed-in users | No | No |
| tutors | Signed-in users | Signed-in users | No | No |
| tutors/{id}/availability | Anyone | Anyone | No | No |
| availability (collection group) | Anyone | n/a | n/a | n/a |
| shifts | Signed-in users | Signed-in users | Signed-in users | No |
| scheduled_notifications | Signed-in users | Signed-in users | No | No |
| drop_in_analytics | No rule in the repository | | | |

"Owner only" means request.auth.uid equals the document ID. Cloud Functions use the Admin SDK, which is not limited by these rules.

Storage: everything is denied by default, except files under users/{userId}, which anyone can read and only that user can write.

Known gaps to review before launch:

1. tutors/{id}/availability allows anyone, even signed-out users, to create documents.
2. The repository copy has no rule for drop_in_analytics.
3. courses and tutors cannot be updated from the app. Changes are made in the Firebase console or by a function.

To deploy rules: firebase deploy --only firestore:rules,storage --project aecap-560c5 (read the warning above first: this replaces the live rules).

## Cloud Functions

The repository has two function codebases (set in firebase/firebase.json):

| Codebase | Folder | Owner |
| --- | --- | --- |
| custom_cloud_functions | firebase/custom_cloud_functions | The team, hand-written |
| functions | firebase/functions | Generated by FlutterFlow, do not edit by hand |

Runtime is Node.js 22 with Cloud Functions v2 (firebase-functions/v2/scheduler).

Other functions to know about:

| Function | Status |
| --- | --- |
| blockNonUriAccounts | US 17, pending deploy ([#61](https://github.com/A-Teh/AEC-Connect/issues/61)). A v2 beforeUserCreated blocking function that rejects new accounts that are not @uri.edu. Not in main's code |
| onSubjectChanged | Not on main or in the repository; deployment status unknown. A comment in main's update_course_availability.js still refers to on_subject_changed.js. Check the Firebase console, under Functions |

### updateCourseAvailability (scheduled availability check)

What it does: a course is "available" when a tutor is on shift right now for the course's subject, and that tutor lists the course code in competencies. The function sets courses.has_available_tutor to true or false and stamps availability_updated_at. The dashboard reads this field to show "Available Now".

When it runs: cron 0,30 12-19 * * 1-4 in the America/New_York time zone. That is Monday to Thursday, every 30 minutes starting at 12:00 PM. The last runs are at 7:00 PM and 7:30 PM, which clear the flags after tutoring ends.

Steps:

1. Work out today's weekday and the current minute of the day in Eastern time.
2. Read every availability slot, every tutor and every course.
3. Keep the tutors whose slot covers the current time (startTime <= now < endTime) on today's weekday.
4. A course is available when its subject matches one of those slots and its code is in that tutor's competencies.
5. Write only the courses whose value changed, in batches of 400.
6. Log how many courses are available and how many documents changed.

Code (firebase/custom_cloud_functions/update_course_availability.js, trimmed to the key parts):

```javascript
const { onSchedule } = require("firebase-functions/v2/scheduler");
const TIME_ZONE = "America/New_York";
const FIELD = "has_available_tutor";

// "1:00 PM" -> minutes since midnight (or null if the text is not a time)
function toMinutes(value) { /* parses h:mm AM/PM */ }

// Current weekday and minutes since midnight in the center's time zone
function nowInZone() { /* uses Intl.DateTimeFormat with TIME_ZONE */ }

async function updateCourseAvailability() {
  const { day, minutes } = nowInZone();
  // read availability, tutors, courses
  // build the set of course codes that have a tutor on shift now
  // batch.update(course, { has_available_tutor, availability_updated_at })
}

// Mon-Thu, every 30 min from 12:00 to 19:30 (Eastern).
exports.updateCourseAvailability = onSchedule(
  { schedule: "0,30 12-19 * * 1-4", timeZone: TIME_ZONE },
  updateCourseAvailability,
);
```

The full file has comments for every step. Times in availability documents must look like 1:00 PM. Any other format is skipped.

### sendScheduledUserAlerts (reminders)

What it does: finds documents in scheduled_notifications where scheduled_time is in the past and notification_sent is false. For each one it sends a push notification ("Tutoring Reminder: CODE") to every device token under that user, then sets notification_sent to true so it is never sent twice.

When it runs: every 30 minutes (onSchedule("every 30 minutes")). A code comment still says "every 1 minute for testing", but the schedule in the code is every 30 minutes.

### FlutterFlow generated functions

Located in firebase/functions/index.js.

| Function | Trigger | What it does |
| --- | --- | --- |
| addFcmToken | Callable from the app | Saves a device push token (see [API Documentation](https://github.com/A-Teh/AEC-Connect/wiki/API-Documentation)) |
| sendPushNotificationsTrigger | New ff_push_notifications document | Sends a push notification right away |
| sendScheduledPushNotifications | Every 5 minutes | Sends push notifications that are due |
| onUserDeleted | A user is deleted | Deletes that user's users document |

### How to deploy

Prerequisites: Node.js 22, the Firebase CLI (npm install -g firebase-tools), and access to project aecap-560c5.

1. Clone the repository and open the firebase folder.
2. Log in: firebase login
3. Install dependencies: cd custom_cloud_functions && npm install && cd ..
4. Deploy the team's functions: firebase deploy --only functions:custom_cloud_functions --project aecap-560c5
5. Deploy a single function: firebase deploy --only functions:custom_cloud_functions:updateCourseAvailability --project aecap-560c5
6. Check it worked in the Firebase console under Build, then Functions. Each function should show its trigger and region. For scheduled functions, open Logs after the next scheduled time.

FlutterFlow can also deploy functions: open Cloud Functions in FlutterFlow, then choose Deploy. The exported function name must match the name in FlutterFlow. To test without waiting: Google Cloud console, then Cloud Scheduler, find the job for the function, then Force run. Scheduled functions need the Blaze (pay as you go) plan.

## Remote Config

Remote Config lets the team change app behavior from the Firebase console, with no new app release. The app reads the values when it starts.

| Parameter | Values | Used for |
| --- | --- | --- |
| signInHeaderText | "Let's get started!" (default) or "Welcome Back" (conditional value) | The live parameter. Read by UserLogin, AccountCreation and CourseCard, and sent as the variant of the log-in events |
| authScreen | separate (default), combined | Designed (docs/ABTEST.md), not built on main. Published in Remote Config, but nothing on main reads it |
| related_tutor_mode | on_tap, auto_show | Designed (docs/ABTEST.md) for US5. Not published in Remote Config and not read through it on main |
| signInPage | Text | Has an in-app default on main only. Not published in Remote Config |

To change a value: Firebase console, then Run, then Remote Config, edit the parameter, then Publish changes.

## A/B testing

Experiments run in Firebase A/B Testing. Each one has a Remote Config parameter, a share of users, and a goal metric. The experiment plans are in docs/ABTEST.md.

| Test | Parameter | Variations | Main goal |
| --- | --- | --- | --- |
| US1 sign-up flow (designed, not built on main) | authScreen | separate (control), combined | Sign-up completion rate (sign_up / sign_up_start) |
| US4 closed-course call to action | Confirm the key name in Remote Config | A: static "Section Closed / Full" badge (control), B: "Join Waitlist Queue" button | Closed-section conversion (join_dropin_queue with is_closed_section true / view_closed_course) |
| US5 related tutors | related_tutor_mode | on_tap (control), auto_show | Related-tutor conversion rate |

How to set up a test:

1. Firebase console, then Run, then A/B Testing, then Create experiment, then Remote Config.
2. Choose the app and the share of users who take part.
3. Pick the parameter and give each variation its value.
4. Choose a goal metric (a custom event from the Metrics section).
5. Start the experiment. Let it run until Firebase reports a leader with enough users.

The app logs the variant name in every account event, so results can also be split in Google Analytics.

## Metrics and Analytics

- Firebase Analytics (Google Analytics 4) collects the events listed in the Metrics section. The app sends them with logFirebaseEvent.
- Firestore also holds a few values on each user (metrics_information), such as the ease-of-sign-up rating.
- Where to look: Firebase console, then Analytics, then Events for counts, and the Google Analytics 4 property for ratios and Explorations.
- Debugging events: use DebugView in the Firebase console while running a debug build.

## AI agent and App Check

- AI agent: the related-tutor suggestions (US5) come from an AI agent set up through FlutterFlow, called Vic by the team. The app sends the course and the tutors on shift, and the agent returns the closest matches. The app then checks every name against the real shift schedule. Full details are in [API Documentation](https://github.com/A-Teh/AEC-Connect/wiki/API-Documentation). It works on Android only for now.
- Firebase App Check: blocks any request that does not come from the real app. This matters because the AI costs money for every request. To review it: Firebase console, then Build, then App Check. Check that the app is registered and that enforcement is on for the services in use.
- Fallback: if the AI is slow or down, the app waits 3 seconds and tells the student to check with reception.

## Other services

| Service | Use |
| --- | --- |
| Firebase Cloud Messaging | Push notifications, including the Notify Me alerts. Device tokens are stored in users/{uid}/fcm_tokens. |
| Cloud Storage | Profile photos under users/{userId} |
| Performance Monitoring | App start and screen timing, enabled in the FlutterFlow project |
| URI Kuali catalog | External course lookup. See [API Documentation](https://github.com/A-Teh/AEC-Connect/wiki/API-Documentation). |

## Wiki history

The same content is published as the project's GitHub Wiki (https://github.com/A-Teh/AEC-Connect/wiki). Every wiki edit is saved in each page's History tab, where you can compare versions or revert to an earlier one.
