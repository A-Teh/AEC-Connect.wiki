AEC Connect stores all of its data in **Cloud Firestore** (project `aecap-560c5`). This page describes every collection: what it is for, how document IDs are made, every field and its type, how collections reference each other, and a JSON Schema for each document.

> ⚠️ **Incomplete:** only `drop_in_analytics` and `courses` are documented in full so far. The other collections appear in the table and the diagram. Their field lists came from sampling a few live documents, so rarely used fields may be missing. Example documents use made-up people.

**Contents:** [Diagram](#database-diagram) · [Collections](#collections-and-documents) · [drop_in_analytics](#drop_in_analytics) · [courses](#courses) · [Relationships](#relationships)

## Database diagram

![Database diagram: Firestore collections, their fields, and how they reference each other](images/database-diagram.svg)

## Collections and documents

| Collection | One document is… | Written by |
|---|---|---|
| `users` | one account (student or staff) | the app, on sign-up and profile setup |
| `courses` | one course, e.g. `CSC 305` | **TBD:** admin page (due end of sprint). `updateCourseAvailability` keeps the availability fields current; reception sets `is_open` |
| `subjects` | one subject area, e.g. `CHM` | **TBD:** admin page (due end of sprint). Reception sets `is_open` through *Classes* |
| `tutors` | one tutor and the courses they can cover | **TBD:** admin page (due end of sprint) |
| `tutors/{id}/availability` | one shift slot for that tutor | **TBD:** admin page (due end of sprint) |
| `drop_in_analytics` | one check-in, **or** one open/close change | the app (*Check In*, *Classes*) |
| `scheduled_notifications` | one reminder to push to a student | the app; sent by `sendScheduledUserAlerts` |
| `users/{id}/fcm_tokens` | one device push token | the app (FlutterFlow push setup) |

---

### drop_in_analytics

* **Purpose:** the AEC's activity log. It holds two kinds of record, told apart by `status`:
  * **Check-in records** (`checked_in`, `signed_out`): one person's visit, from arrival to sign-out.
  * **Change records** (`opened`, `closed`): reception opening or closing a subject or section.
* **Document ID:**
  * Check-ins use `{milliseconds since epoch}-{user id}`, so IDs sort by arrival time.
  * Change records use an auto-generated ID.
* **Who reads it:** the *Check In* page, which streams `status == "checked_in"` for the list and the **Here now** count, and staffing reports.

**Example check-in document**
```json
{
  "name": "Jordan Rivera",
  "role": "student",
  "student_id": "100123456",
  "user_ref": "/users/abc123",
  "subject": "CHM",
  "section_id": "CHM 101",
  "course_ref": "/courses/CHM101",
  "subject_status_at_checkin": true,
  "tutor_available_at_checkin": true,
  "status": "signed_out",
  "checked_in_time": "December 7, 2026 at 3:37:00 PM UTC-5",
  "checked_in_by": "/users/reception01",
  "signed_out_time": "December 7, 2026 at 4:10:12 PM UTC-5",
  "signed_out_by": "/users/reception01"
}
```

**Fields and data types**

| Field | Type | Kind | Description |
|---|---|---|---|
| `status` | string | both | `checked_in`, `signed_out`, `opened` or `closed` |
| `name` | string | check-in | Display name at check-in time |
| `role` | string | check-in | `student` or `tutor` |
| `student_id` | string | check-in | URI student ID as entered |
| `user_ref` | reference → `users` | check-in | The person checked in |
| `subject` | string | both | Subject abbreviation, e.g. `CHM` |
| `section_id` | string | both | Course code, e.g. `CHM 101`. Absent when a whole subject changed |
| `course_ref` | reference → `courses` | check-in | The course they came for, if one was chosen |
| `competencies` | list&lt;string&gt; | check-in (tutor) | The tutor's courses within this subject |
| `subject_status_at_checkin` | boolean | check-in | Whether the subject was open on arrival |
| `tutor_available_at_checkin` | boolean | check-in | Whether a tutor covered the course on arrival |
| `checked_in_time` | timestamp | check-in | Server time of arrival |
| `checked_in_by` | reference → `users` | check-in | Reception account that checked them in |
| `signed_out_time` | timestamp | check-in | Server time of sign-out. Absent while checked in |
| `signed_out_by` | reference → `users` | check-in | Who signed them out. Absent for automatic sign-outs |
| `changed_at` | timestamp | change | When the subject or section was opened or closed |
| `changed_by` | reference → `users` | change | Who opened or closed it |

**JSON Schema**
```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "DropInAnalytics",
  "description": "A check-in record or an open/close change record in drop_in_analytics",
  "type": "object",
  "properties": {
    "status": { "type": "string", "enum": ["checked_in", "signed_out", "opened", "closed"] },
    "name": { "type": "string" },
    "role": { "type": "string", "enum": ["student", "tutor"] },
    "student_id": { "type": "string", "pattern": "^[0-9]+$" },
    "user_ref": { "type": "string", "description": "Firestore reference to /users/{id}" },
    "subject": { "type": "string", "examples": ["CHM"] },
    "section_id": { "type": "string", "examples": ["CHM 101"] },
    "course_ref": { "type": "string", "description": "Firestore reference to /courses/{id}" },
    "competencies": { "type": "array", "items": { "type": "string" } },
    "subject_status_at_checkin": { "type": "boolean" },
    "tutor_available_at_checkin": { "type": "boolean" },
    "checked_in_time": { "type": "string", "format": "date-time" },
    "checked_in_by": { "type": "string", "description": "Firestore reference to /users/{id}" },
    "signed_out_time": { "type": "string", "format": "date-time" },
    "signed_out_by": { "type": "string", "description": "Firestore reference to /users/{id}" },
    "changed_at": { "type": "string", "format": "date-time" },
    "changed_by": { "type": "string", "description": "Firestore reference to /users/{id}" }
  },
  "required": ["status"],
  "allOf": [
    {
      "if": { "properties": { "status": { "enum": ["checked_in", "signed_out"] } } },
      "then": { "required": ["name", "role", "user_ref", "subject", "checked_in_time"] }
    },
    {
      "if": { "properties": { "status": { "enum": ["opened", "closed"] } } },
      "then": { "required": ["subject", "changed_at", "changed_by"] }
    }
  ]
}
```

---

### courses

* **Purpose:** one document per course the AEC supports (63 today). It drives the dashboard cards.
* **Document ID:** auto-generated. Look courses up by `course_code`.
* **Created and edited by:** **TBD.** Admins will manage courses on the admin page due at the end of this sprint. Document the fields it sets here once it ships.
* **Kept current by:** `updateCourseAvailability`, which rewrites the three availability fields every 30 minutes during tutoring hours and whenever a subject is opened or closed.

| Field | Type | Description |
|---|---|---|
| `course_code` | string | e.g. `CSC 305` |
| `course_name` | string | e.g. `Software Engineering` |
| `description` | string | Catalog description |
| `subject` | string | Subject abbreviation. Matches `subjects.abbreviation` |
| `is_active` | boolean | Shown in the app at all |
| `is_open` | boolean | Section open for drop-in. Reception sets it |
| `has_available_tutor` | boolean | A tutor on shift covers this course right now |
| `available_tutors` | list&lt;reference → `tutors`&gt; | Those tutors |
| `availability_updated_at` | timestamp | When the function last changed the fields above |

**JSON Schema**
```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Course",
  "type": "object",
  "properties": {
    "course_code": { "type": "string", "pattern": "^[A-Z]{3} [0-9]{3}[A-Z]?$" },
    "course_name": { "type": "string" },
    "description": { "type": "string" },
    "subject": { "type": "string" },
    "is_active": { "type": "boolean" },
    "is_open": { "type": "boolean" },
    "has_available_tutor": { "type": "boolean" },
    "available_tutors": { "type": "array", "items": { "type": "string", "description": "Firestore reference to /tutors/{id}" } },
    "availability_updated_at": { "type": "string", "format": "date-time" }
  },
  "required": ["course_code", "course_name", "subject", "is_active", "is_open", "has_available_tutor"]
}
```

## Relationships

* `drop_in_analytics.user_ref`, `checked_in_by`, `signed_out_by` and `changed_by` point to `users`.
* `drop_in_analytics.course_ref` points to `courses`.
* `courses.subject` matches `subjects.abbreviation` by value, not by reference. Closing a subject closes all of its courses.
* `courses.available_tutors[]` points to `tutors`. A tutor covers a course when the course code is in `tutors.competencies` **and** they have an `availability` slot now.
* `scheduled_notifications.user_ref` points to `users`. Pushes go to the tokens in `users/{id}/fcm_tokens`.
