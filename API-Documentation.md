# API Documentation

## Purpose

This section documents every API the app talks to: the web API it calls, the AI agent, and the Cloud Functions the team owns. For each one you will find what it is for, the endpoint, the request and response formats, and how it is authenticated.

| API | Type | Used by |
| --- | --- | --- |
| URI course catalog (Kuali) | External web API, GET | ProfileSetup course lookup |
| AI agent (Vic) | AI agent configured in FlutterFlow | "Find a Tutor with Related Experience" (US5) |
| addFcmToken | Firebase callable Cloud Function | Saves a device's push token |
| Triggered and scheduled Cloud Functions | Event or schedule, no public endpoint | Availability, reminders, push, cleanup |

## 1. URI course catalog API

### Purpose

Looks up a course by code in the University of Rhode Island course catalog. ProfileSetup uses it to check a course a student types in and to return the official course code and title.

### Endpoint

| Item | Value |
| --- | --- |
| Name in FlutterFlow | Query URI Course (class QueryURICourseCall in lib/backend/api_requests/api_calls.dart) |
| Method | GET |
| URL | https://uri.kuali.co/api/v1/catalog/courses/67d1d5f37a3472af016158a7 |
| Caching | Off |
| Streaming | No |

### Request format

No headers and no body. One query parameter:

| Parameter | Type | Required | Description |
| --- | --- | --- | --- |
| q | string | Yes | Course code to search for, for example CSC305. The app default is CSC305. |

```http
GET /api/v1/catalog/courses/67d1d5f37a3472af016158a7?q=CSC305 HTTP/1.1
Host: uri.kuali.co
```

### Response format

The response is a JSON array. The app reads two fields from each item:

| App field | JSON path | Type |
| --- | --- | --- |
| courseCode | $[:].__catalogCourseId | string |
| courseTitle | $[:].title | string |

```json
[
  {
    "__catalogCourseId": "CSC305",
    "title": "Software Engineering Project"
  }
]
```

JSON schema of the part of the response the app uses:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "CourseSearchResponse",
  "description": "Array of catalog courses returned by the URI Kuali course catalog",
  "type": "array",
  "items": {
    "type": "object",
    "properties": {
      "__catalogCourseId": { "description": "Course code, for example CSC305", "type": "string" },
      "title": { "description": "Course title", "type": "string" }
    },
    "required": ["__catalogCourseId", "title"]
  }
}
```

### Authentication

None. This is a public catalog endpoint, so the app sends no API key. There is nothing to rotate or store.

### Errors

If the call fails or returns an empty array, the app treats the course as not found and does not add it to the profile.

## 2. AI agent (US5)

### Purpose

When no tutor on shift covers a student's course, an AI agent (the team calls it Vic) suggests tutors who are on shift and know a related course, for example CHM 102 for a student who needs CHM 101. It powers the "Find a Tutor with Related Experience" button on the course page.

The agent is set up through FlutterFlow's AI agent feature, so there is no separate server or REST URL in the repository. FlutterFlow calls the model for the app. The feature works on Android only for now.

> Unverified: the previous version of this wiki described the model as Gemini through Firebase AI Logic. Confirm the model and the provider in FlutterFlow (AI Agents) and the Firebase console, then fix this note.

### How it works

1. The course has no tutor on shift. The student taps "Find a Tutor with Related Experience".
2. The app sends the AI the student's course and the list of every tutor currently on shift, each with the courses that tutor knows.
3. The AI picks the tutors whose courses are closest to the student's course.
4. The app double-checks the answer. Every suggested name is compared with the real shift schedule, so the AI cannot invent a tutor or suggest someone who is not working.
5. The app shows each tutor's name, the related course and the time left on their shift, with a Join Queue button.

### When it is called

| Variation | When the app calls the agent |
| --- | --- |
| A (control, related_tutor_mode = on_tap) | When the student taps "Find a Tutor with Related Experience" |
| B (treatment, related_tutor_mode = auto_show) | Automatically when the course page loads with no direct tutor |

Course pages that have a tutor on shift for the course never call it.

### Timeout behavior

The app waits 3 seconds. If the AI has not answered by then, the app stops waiting, tells the student to check with reception, and logs the ai_match_unavailable event. The student can tap the button again.

### Request and response

| Direction | Field | Type | Description |
| --- | --- | --- | --- |
| Request (input to the agent) | course_code | string | Course with no direct tutor, for example CHM 101 |
| Request (input to the agent) | tutors_on_shift[] | array | Every tutor on shift now, each with tutor_id, name and courses (the courses the tutor knows) |
| Response | tutors[].tutor_id | string | ID of a suggested tutor |
| Response | tutors[].name | string | Name shown on the card |
| Response | tutors[].related_course | string | The course that makes this tutor a related match, for example CHM 102 |

The time left on the shift is not asked from the AI. The app works it out from the tutor's availability slot after it has checked the name.

Rules the app applies to the response:

- Names that are not on the real shift schedule are dropped.
- The response is ranked best match first. Variation B shows the top 2 and links to "See all related tutors".
- An empty list shows "No tutors with related experience are on shift right now" and offers "Notify Me When Available" (related_match_none, notify_me_tapped).

JSON schema of the response the app expects:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "RelatedTutorsResponse",
  "description": "Ranked tutors with related experience for a course with no direct tutor",
  "type": "object",
  "properties": {
    "tutors": {
      "description": "Tutors on shift, best match first",
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "tutor_id": { "description": "ID of the tutor", "type": "string" },
          "name": { "description": "Name shown on the tutor card", "type": "string" },
          "related_course": { "description": "Related course that makes this tutor a match", "type": "string" }
        },
        "required": ["tutor_id", "name", "related_course"]
      }
    }
  },
  "required": ["tutors"]
}
```

The exact field names above are the team's contract with the agent as described in the project documents. Confirm them against the agent's prompt and output settings in FlutterFlow (AI Agents) before relying on them.

### Authentication and key management

| Item | Value |
| --- | --- |
| Endpoint | Managed by FlutterFlow's AI agent. No URL is stored in the app code. |
| Authentication | The model provider key is held in FlutterFlow, not in the app. Firebase App Check also blocks any request that does not come from the real app. |
| Where to see it | FlutterFlow, then AI Agents. |

Key management rules for this agent (and any future paid API):

1. Never put an API key in a page, component or custom Dart file. Anything in the app bundle can be read by users.
2. Keep the key in the FlutterFlow AI agent settings (or as a private value on a Cloud Function), so the key never reaches the device.
3. Keep App Check turned on. Without it, anyone who finds the endpoint can run up the bill.
4. If a key leaks, revoke it in the provider's console, create a new one, and update the stored value in FlutterFlow. Then publish again.

## 3. Cloud Functions

The team's functions live in firebase/custom_cloud_functions. FlutterFlow generates the rest in firebase/functions. The [Backend Services](https://github.com/A-Teh/AEC-Connect/wiki/Backend-Services) section has the code, triggers and deployment steps. Only one function can be called directly by the app.

### 3.1 addFcmToken

| Item | Value |
| --- | --- |
| Purpose | Saves a device's push token under the signed-in user, and removes the same token from any other user |
| Type | Firebase callable function (HTTPS), file firebase/functions/index.js |
| Called from | The app, after the user allows notifications |
| Authentication | Required. The Firebase Authentication ID token is sent automatically by the callable function client. A call with no signed-in user is rejected. |

Request body:

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| userDocPath | string | Yes | Path of the user document, for example users/Zk3p9X... |
| fcmToken | string | Yes | The device's Firebase Cloud Messaging token |
| deviceType | string | Yes | Android, iOS, or Web |

```json
{
  "userDocPath": "users/Zk3p9XqLm2VhT7aBcD4eFgHiJ5k1",
  "fcmToken": "eXaMpLeToKen:APA91b...",
  "deviceType": "Android"
}
```

Response: a plain string.

| Response | Meaning |
| --- | --- |
| Successfully added FCM token! | A new token document was created |
| FCM token already exists for this user. Ignoring... | Nothing to do |
| Failed: Unauthenticated calls are not allowed. | No signed-in user |
| Invalid arguments encoutered when adding FCM token. | A field is missing or empty (the spelling of "encoutered" is in the code) |
| Failed: Authenticated user doesn't match user provided. | userDocPath belongs to a different user |

JSON schema of the request:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "AddFcmTokenRequest",
  "description": "Request body for the addFcmToken callable function",
  "type": "object",
  "properties": {
    "userDocPath": { "description": "Path of the user document", "type": "string", "pattern": "^users/.+" },
    "fcmToken": { "description": "Firebase Cloud Messaging device token", "type": "string", "minLength": 1 },
    "deviceType": { "description": "Device platform", "type": "string", "enum": ["Android", "iOS", "Web"] }
  },
  "required": ["userDocPath", "fcmToken", "deviceType"]
}
```

### 3.2 Triggered and scheduled functions

These have no public endpoint. They run on a schedule or when data changes.

| Function | Trigger | Summary |
| --- | --- | --- |
| updateCourseAvailability | Schedule 0,30 12-19 * * 1-4 (America/New_York) | Sets courses.has_available_tutor |
| sendScheduledUserAlerts | Schedule, every 30 minutes | Sends due reminders from scheduled_notifications |
| sendPushNotificationsTrigger | New document in ff_push_notifications | Sends a push notification right away |
| sendScheduledPushNotifications | Schedule, every 5 minutes | Sends push notifications whose scheduled_time is due |
| onUserDeleted | A user is deleted in Firebase Authentication | Deletes that user's users document |

Not on main: blockNonUriAccounts (runs before a new account is created and rejects emails that are not @uri.edu) is US 17, pending deploy ([#61](https://github.com/A-Teh/AEC-Connect/issues/61)). onSubjectChanged is not on main or in the repository, and its deployment status is unknown.

### 3.3 Private API routing

firebase/functions/api_manager.js contains FlutterFlow's helper for private API calls. The list of private calls (callMap) is empty, so no private API is routed through the Cloud Functions at the moment.
