How each Firebase service is configured for AEC Connect, and where to change it.

**Contents:** [Authentication](#authentication) · [Cloud Functions](#cloud-functions) · [Database security](#database-security) · [Metrics and analytics](#metricsanalytics) · [A/B testing](#ab-testing) · [Remote Config](#remote-configuration) · [Other services](#other-services)

## Authentication

| | |
|---|---|
| **Methods** | Email and password (`createAccountWithEmail`, `signInWithEmail`), and Google sign-in (`signInWithGoogle`) |
| **Configured in** | Firebase console → Authentication → Sign-in method; FlutterFlow → Settings → Authentication |
| **User document** | On sign-up, FlutterFlow creates `users/{uid}`. Profile setup then adds the phone number, student ID and courses |
| **Roles** | `users.user_roles` (list of `EnumRole`: `student`, `tutor`, `receptionist`, `administrator`). Users with `receptionist` see a **Switch to Receptionist View** link on Profile Setup, which opens *Classes* and *Check In*. How `administrator` reaches the admin page is **TBD** |

## Cloud Functions

| Function | Trigger | Purpose | Source |
|---|---|---|---|
| `updateCourseAvailability` | Scheduled, Mon–Thu, 12:00–19:30 ET | Recalculates which courses have a tutor on shift | `update_course_availability.js` |
| `onSubjectChanged` | Firestore write to `subjects/{id}` | Recalculates straight away when a subject opens or closes | `on_subject_changed.js` |
| `sendScheduledUserAlerts` | Scheduled, every 30 min | Sends due reminders by push | `send_scheduled_user_alerts.js` |

**Deployment:** the functions are added under FlutterFlow → Cloud Functions, and the export names in `index.js` must match. Deploy from FlutterFlow. To deploy from the CLI instead, run `firebase deploy --only functions` from `firebase/`.

> ⚠️ **Unverified:** the CLI deployment route hasn't been tried. Deploying from the CLI can overwrite functions FlutterFlow deployed, so check with the team first.

**Example: the core of `onSubjectChanged`**
```javascript
exports.onSubjectChanged = functions.firestore
  .document("subjects/{subjectId}")
  .onWrite(async (change) => {
    const before = change.before.exists ? change.before.data() : null;
    const after = change.after.exists ? change.after.data() : null;
    // Only is_open matters; ignore writes that don't change it.
    if (before && after && before.is_open === after.is_open) return null;
    await runCourseAvailabilityUpdate();
    return null;
  });
```

## Database security

Rules live in `firebase/firestore.rules`. FlutterFlow generates and deploys them from **Firestore → Settings → Rules**.

| Collection | Read | Create | Update | Delete |
|---|---|---|---|---|
| `users/{uid}` | owner only | owner only | owner only | never |
| `courses` | anyone | TBD (admin page) | TBD (admin page) | TBD (admin page) |
| `tutors` | signed in | TBD (admin page) | TBD (admin page) | TBD (admin page) |
| `subjects` | TBD (admin page) | TBD (admin page) | TBD (admin page) | TBD (admin page) |
| `tutors/*/availability` | anyone | TBD (admin page) | TBD (admin page) | TBD (admin page) |
| `scheduled_notifications` | signed in | signed in | never | never |
| `shifts` | signed in | signed in | signed in | never |

> ⚠️ **Unverified:** the repo's rules still list a `shifts` collection, which no longer appears in the database. It may be left over from an earlier design.

> ⚠️ **Known gap:** the copy of `firestore.rules` in the repo has no rules for `subjects` or `drop_in_analytics`, yet the app writes to both. The deployed rules must therefore differ from the repo. Before changing rules, export the live rules from the Firebase console and commit them, so this table matches what is actually deployed. The `courses`, `tutors`, `subjects` and `availability` rows stay **TBD** until the admin page decides who may write them.

## Metrics/Analytics

Events are logged with Google Analytics for Firebase (`firebase_analytics`), and the HEART mapping is on the [Metrics](Metrics) page.

| Event | Logged when | HEART area |
|---|---|---|
| `auth_screen_view` | The first auth screen appears | Adoption |
| `sign_up_start` / `signup_start` | Sign-up starts | Adoption |
| `sign_up` / `signup_complete` / `signup_failed` | An account is created, or creation fails | Adoption |
| `login_start` / `login` / `login_complete` | Log-in | Engagement |
| `auth_ease_rating`, `app_rating` | The user answers a rating prompt | Happiness |
| `no_direct_tutor_view` | A course page has no tutor on shift | Task success |
| `join_dropin_queue` | A student joins a tutor's queue | Engagement, task success |

Check-ins are also stored in Firestore (`drop_in_analytics`) for staffing reports.

> ⚠️ **Unverified:** the event names come from the app's action chains, but the *Logged when* and *HEART area* columns are our reading of them and haven't been checked in GA4 DebugView. `join_dropin_queue` is still logged by the course card although the Join Queue button was replaced by **Notify Me**. Confirm when it fires now.

## A/B testing

Full write-ups are in [`docs/ABTEST.md`](https://github.com/A-Teh/AEC-Connect/blob/main/docs/ABTEST.md).

| Test | Story | Remote Config parameter | Primary metric | Status |
|---|---|---|---|---|
| Sign-in heading text | US7 | `signInHeaderText`: "Let's get started!" or "Welcome Back" | ⚠️ unverified | Ran on Android (branch `br_US7_Metrics_ABTest`, Nov 2026) |
| Combined vs. separate sign-up / log-in screen | US1 | `authScreen`: `separate` (default) or `combined` | `signup_complete / auth_screen_view` | Live on Android and Web |
| Related-tutor button vs. auto-shown suggestions | US5 | `related_tutor_mode`: `on_tap` or `auto_show` | `join_dropin_queue[is_adjacent_match] / no_direct_tutor_view` | Designed |
| Closed-course waitlist button vs. closed badge | US4 | (not yet created) | `join_dropin_queue[is_closed_section] / view_closed_course` | Designed |

## Remote configuration

| Parameter | Type | Default | Controls |
|---|---|---|---|
| `signInHeaderText` | String | ⚠️ unverified (the login screen currently shows "Let's get started!") | The heading on User Login and Account Creation |
| `authScreen` | String | `separate` | Which first screen new users see (US1 A/B test) |

> ⚠️ **Unverified, possible conflict:** the app's pages read `signInHeaderText`, but nothing on `main` reads `authScreen`. The `authScreen` test in `docs/ABTEST.md` may live only on a branch or be unbuilt. Check Remote Config in the Firebase console and the experiment list in A/B Testing, then correct both tables.

Change values in **Firebase console → Remote Config**. FlutterFlow must declare the same parameter and default, so the app behaves the same before the first fetch.

## Other services

* **Cloud Messaging:** push reminders. Tokens are stored in `users/{id}/fcm_tokens`.
* **AI Logic (Gemini):** related-tutor matching. See [API Documentation](API-Documentation#2-gemini-through-firebase-ai-logic-our-ai).
* **App Check:** attests that AI Logic requests come from the real app.
* **Performance Monitoring:** automatic app start and network traces.

> ⚠️ **Unverified:** whether App Check enforcement and Performance Monitoring are actually turned on hasn't been checked in the Firebase console.
