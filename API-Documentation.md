This page documents every API the app calls, and our own Cloud Functions: what each one does, how it is called, and what it returns.

**Contents:** [Summary](#api-endpoints) · [URI course catalog](#1-uri-course-catalog-kuali) · [Gemini through AI Logic](#2-gemini-through-firebase-ai-logic-our-ai) · [Cloud Functions](#3-cloud-functions) · [Authentication](#authentication)

## API endpoints

| # | API | Type | Called by | Auth |
|---|---|---|---|---|
| 1 | URI course catalog | REST `GET` | app (`QueryURICourse`) | none |
| 2 | Gemini, through Firebase AI Logic | Firebase SDK | app (`askVic`) | App Check + signed-in user |
| 3a | `updateCourseAvailability` | Scheduled function | Cloud Scheduler | Google service account |
| 3b | `onSubjectChanged` | Firestore trigger | Firestore | Google service account |
| 3c | `sendScheduledUserAlerts` | Scheduled function | Cloud Scheduler | Google service account |

None of our Cloud Functions has an HTTP endpoint. The app can't call them; they run on a schedule or when data changes.

---

## 1. URI course catalog (Kuali)

**Purpose:** looks up a course's official title so that our AI can reason about related courses, for example that `CHM 102` is *General Chemistry II*.

| | |
|---|---|
| **Method** | `GET` |
| **URL** | `https://uri.kuali.co/api/v1/catalog/courses/67d1d5f37a3472af016158a7` |
| **Query parameter** | `q`: the course code without spaces, e.g. `CHM102` |
| **Headers** | none |
| **Timeout** | 1.2 s in `findRelatedTutors`. Matching continues without the title if it times out |

**Example request**
```
GET https://uri.kuali.co/api/v1/catalog/courses/67d1d5f37a3472af016158a7?q=CHM102
```

**Response:** a JSON array of matching catalog courses. The app reads two fields:

```json
[
  {
    "__catalogCourseId": "CHM102",
    "title": "General Chemistry II"
  }
]
```

**JSON Schema (fields used)**
```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "KualiCourseSearchResponse",
  "type": "array",
  "items": {
    "type": "object",
    "properties": {
      "__catalogCourseId": { "type": "string" },
      "title": { "type": "string" }
    },
    "required": ["__catalogCourseId", "title"]
  }
}
```

---

## 2. Gemini through Firebase AI Logic (our AI)

**Purpose:** when no tutor on shift covers a student's course, `findRelatedTutors` asks Gemini to rank the tutors who *are* on shift by how related their courses are.

* **How it is called:** the `askVic(prompt)` custom action uses `FirebaseAI.googleAI()`. It tries these models in order and returns the first non-empty reply: `gemini-3.1-flash-lite`, `gemini-flash-lite-latest`, `gemini-2.5-flash`, `gemini-3.5-flash`.
* **Input:** a text prompt with the student's course and its catalog title, plus each on-shift tutor's name and competencies.
* **Output:** text, which `findRelatedTutors` turns into a list of `{ tutor, relatedCourse }`.
* **Failure:** if no model answers, `askVic` returns `null` and the course page shows the "temporarily unavailable" message.

> ⚠️ **Unverified:** the model list, the 1.2 s catalog timeout and the failure message were copied from the custom code and may have changed. Model names change often, so check `askVic` and `findRelatedTutors` before relying on them.

---

## 3. Cloud Functions

Source: `firebase/custom_cloud_functions/`. Deployed through FlutterFlow. More detail is in [Backend Services](Backend-Services#cloud-functions).

### 3a. `updateCourseAvailability`

| | |
|---|---|
| **Trigger** | Schedule (America/New_York), Mon–Thu: every 30 min from 12:00 to 18:30, plus 19:00 and 19:30 to clear the fields once tutoring ends |
| **Reads** | `subjects`, `tutors`, `tutors/*/availability`, `courses` |
| **Writes** | `courses.{has_available_tutor, available_tutors, availability_updated_at}` |
| **Rule** | A course is available when a tutor has a slot covering *now* for the course's subject, **and** the course code is in that tutor's `competencies`, **and** the subject is open |

### 3b. `onSubjectChanged`

| | |
|---|---|
| **Trigger** | Firestore `onWrite` on `subjects/{subjectId}` (1st-gen trigger: deploys without Eventarc permissions) |
| **Does** | Runs the same update as 3a straight away, but only when `is_open` actually changed |

### 3c. `sendScheduledUserAlerts`

| | |
|---|---|
| **Trigger** | Schedule: every 30 minutes |
| **Reads** | `scheduled_notifications` where `scheduled_time <= now` and `notification_sent == false` |
| **Does** | Sends a push to each token in `users/{id}/fcm_tokens`, then sets `notification_sent: true` |
| **Push payload** | title `Tutoring Reminder: {course_code}`, body `Your scheduled reminder for {course_code} is happening now!` |

## Authentication

* **URI catalog:** public. No key or header is needed.
* **Gemini:** no API key is stored in the app. Requests go through Firebase AI Logic, which attaches the **App Check** token and the signed-in user. The Gemini Developer API is enabled on the Firebase project.
* **Cloud Functions:** they run as the project's default service account through the Admin SDK, so Firestore security rules don't apply to them. Nothing outside Google can invoke them.
* **Secrets:** the service-account key used for admin scripts is **never committed**. Keep it outside the repo.
