# Database Schema

## Purpose

All app data is in Cloud Firestore (project aecap-560c5). This section lists every collection, its fields and data types, how the collections relate, and a JSON schema for each. Schemas use JSON Schema draft 2020-12.

## Collections

| Collection | Path | Holds |
| --- | --- | --- |
| users | users/{uid} | One document per account: profile, role details, notification settings, metrics values |
| fcm_tokens | users/{uid}/fcm_tokens/{id} | Push notification device tokens for that user |
| courses | courses/{id} | Tutoring courses and whether a tutor is available now |
| tutors | tutors/{id} | Tutor name and the course codes the tutor can help with |
| availability | tutors/{id}/availability/{id} | A tutor's weekly shift slots |
| shifts | shifts/{id} | Tutor shifts by term |
| scheduled_notifications | scheduled_notifications/{id} | Reminders waiting to be sent. This is where Notify Me requests are stored (confirm in FlutterFlow) |
| drop_in_analytics | drop_in_analytics/{id} | One record per drop-in visit (check-in and sign-out) |
| ff_push_notifications | ff_push_notifications/{id} | Created by FlutterFlow's push notification feature |

## Database diagram

![Database diagram: Firestore collections, their fields, and how they reference each other](images/database-diagram.svg)

## Relationships

| From | Field | To | Meaning |
| --- | --- | --- | --- |
| users | uid | tutors | A user with the tutor role has a matching tutor record |
| tutors | availability sub-collection | availability | One tutor has many weekly slots |
| tutors | competencies | courses | A course code in competencies links a tutor to that course |
| availability | subject | courses | A slot's subject matches the subject of the courses it covers |
| scheduled_notifications | user_ref | users | The user who gets the reminder |
| scheduled_notifications | course_code | courses | The course the reminder is about |
| drop_in_analytics | user_ref | users | The student who checked in |
| drop_in_analytics | class_code | courses | The course the student came for |
| users | fcm_tokens sub-collection | fcm_tokens | One user has many device tokens |

Relationships are by field value (course_code, subject, a document reference), not enforced by Firestore.

## Enumerations

| Enum | Values | Used by |
| --- | --- | --- |
| EnumRole | student, tutor, receptionist, administrator | users.user_roles, drop_in_analytics.role |
| EnumStatus | active, on_leave, former | users.tutor_information.employee_status |
| EnumPermissions | None | users.staff_information.employee_permissions |

## users

Fields: email, display_name, photo_url, uid, created_time, phone_number, user_roles (list of EnumRole), student_information (studentID, majors, acedemic_year, subjects_needed), tutor_information (employee_id, employee_status, hire_date, competency_courses, familiar_courses, subjects, bio, offered_languages), staff_information (employee_id, employee_title, employee_permissions), notification_information (do_push, do_email, do_sms, phone, fcm_tokens), metrics_information (SIGN-IN_auth_variant, SIGN-IN_auth_ease_rating, SIGN-IN_rating_shown, times_authenticated, app_rating_latest, app_rating_history, app_rating_last_asked). The field acedemic_year is spelled that way in the code and the database.

Example document:

```json
{
  "email": "jamie_rivera@uri.edu",
  "display_name": "Jamie Rivera",
  "uid": "Zk3p9XqLm2VhT7aBcD4eFgHiJ5k1",
  "created_time": "2026-10-02T14:05:00Z",
  "phone_number": "4015551234",
  "user_roles": ["student"],
  "student_information": {
    "studentID": "123456789",
    "majors": ["Chemistry"],
    "acedemic_year": "Sophomore",
    "subjects_needed": ["CHM 101", "MTH 141"]
  },
  "notification_information": { "do_push": true, "do_email": false, "do_sms": false },
  "metrics_information": { "SIGN-IN_auth_variant": "separate", "SIGN-IN_auth_ease_rating": 5, "times_authenticated": 3 }
}
```

JSON schema:

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "User",
  "description": "Schema for documents in the users collection",
  "type": "object",
  "properties": {
    "email": { "description": "URI email address", "type": "string", "format": "email" },
    "display_name": { "description": "Name shown in the app", "type": "string" },
    "photo_url": { "description": "Profile photo URL", "type": "string", "format": "uri" },
    "uid": { "description": "Firebase Authentication user ID", "type": "string" },
    "created_time": { "description": "When the account was created", "type": "string", "format": "date-time" },
    "phone_number": { "description": "Phone number used for notifications", "type": "string" },
    "user_roles": { "description": "Roles of this user", "type": "array", "items": { "enum": ["student", "tutor", "receptionist", "administrator"] } },
    "student_information": {
      "type": "object",
      "properties": {
        "studentID": { "description": "URI student ID", "type": "string" },
        "majors": { "type": "array", "items": { "type": "string" } },
        "acedemic_year": { "description": "Freshman, Sophomore, Junior or Senior", "type": "string" },
        "subjects_needed": { "description": "Courses the student wants tutoring for", "type": "array", "items": { "type": "string" } }
      }
    },
    "tutor_information": {
      "type": "object",
      "properties": {
        "employee_id": { "type": "string" },
        "employee_status": { "enum": ["active", "on_leave", "former"] },
        "hire_date": { "type": "string", "format": "date-time" },
        "competency_courses": { "type": "array", "items": { "type": "string" } },
        "familiar_courses": { "type": "array", "items": { "type": "string" } },
        "subjects": { "type": "array", "items": { "type": "string" } },
        "bio": { "type": "string" },
        "offered_languages": { "type": "array", "items": { "type": "string" } }
      }
    },
    "staff_information": {
      "type": "object",
      "properties": {
        "employee_id": { "type": "string" },
        "employee_title": { "type": "string" },
        "employee_permissions": { "type": "array", "items": { "enum": ["None"] } }
      }
    },
    "notification_information": {
      "type": "object",
      "properties": {
        "do_push": { "type": "boolean" },
        "do_email": { "type": "boolean" },
        "do_sms": { "type": "boolean" },
        "phone": { "type": "string" },
        "fcm_tokens": { "type": "array", "items": { "type": "string" } }
      }
    },
    "metrics_information": {
      "type": "object",
      "properties": {
        "SIGN-IN_auth_variant": { "description": "A/B variant seen at sign-in", "type": "string" },
        "SIGN-IN_auth_ease_rating": { "description": "Ease-of-sign-up rating, 1 to 5", "type": "integer", "minimum": 1, "maximum": 5 },
        "SIGN-IN_rating_shown": { "description": "True once the rating prompt was shown", "type": "boolean" },
        "times_authenticated": { "description": "Number of log-ins", "type": "integer" },
        "app_rating_latest": { "type": "integer" },
        "app_rating_history": { "type": "array", "items": { "type": "integer" } },
        "app_rating_last_asked": { "type": "string", "format": "date-time" }
      }
    }
  },
  "required": ["email", "uid"]
}
```

## fcm_tokens (sub-collection of users)

Created by the addFcmToken function and by FlutterFlow's push setup. Fields: fcm_token, device_type, created_at.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "FcmToken",
  "description": "A push notification token for one device of one user",
  "type": "object",
  "properties": {
    "fcm_token": { "description": "Firebase Cloud Messaging device token", "type": "string" },
    "device_type": { "description": "Device platform", "enum": ["Android", "iOS", "Web"] },
    "created_at": { "description": "When the token was saved", "type": "string", "format": "date-time" }
  },
  "required": ["fcm_token", "device_type"]
}
```

## courses

Fields: course_code (for example CHM 101), subject (CHM), is_active, course_name, description, has_available_tutor, availability_updated_at. The updateCourseAvailability function writes has_available_tutor and availability_updated_at.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Course",
  "description": "Schema for documents in the courses collection",
  "type": "object",
  "properties": {
    "course_code": { "description": "Course code, for example CHM 101", "type": "string" },
    "subject": { "description": "Subject prefix, for example CHM", "type": "string" },
    "is_active": { "description": "True when the course is open for drop-in tutoring", "type": "boolean" },
    "course_name": { "description": "Course title", "type": "string" },
    "description": { "description": "Course description", "type": "string" },
    "has_available_tutor": { "description": "True when a tutor for this course is on shift now", "type": "boolean" },
    "availability_updated_at": { "description": "When the availability function last changed this value", "type": "string", "format": "date-time" }
  },
  "required": ["course_code", "subject"]
}
```

## tutors

Fields: name, competencies (course codes the tutor can help with). A composite index on competencies (array contains) plus name is defined in firestore.indexes.json.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Tutor",
  "description": "Schema for documents in the tutors collection",
  "type": "object",
  "properties": {
    "name": { "description": "Tutor name", "type": "string" },
    "competencies": { "description": "Course codes the tutor can help with", "type": "array", "items": { "type": "string" } }
  },
  "required": ["name", "competencies"]
}
```

## availability (sub-collection of tutors)

Fields: dayOfWeek (for example monday), startTime and endTime (text such as 1:00 PM), subject.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "AvailabilitySlot",
  "description": "One weekly shift slot of a tutor",
  "type": "object",
  "properties": {
    "dayOfWeek": { "description": "Lowercase weekday name", "enum": ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"] },
    "startTime": { "description": "Start time as text, for example 1:00 PM", "type": "string", "pattern": "^\\d{1,2}:\\d{2} ?(AM|PM|am|pm)$" },
    "endTime": { "description": "End time as text, for example 3:30 PM", "type": "string", "pattern": "^\\d{1,2}:\\d{2} ?(AM|PM|am|pm)$" },
    "subject": { "description": "Subject the tutor covers in this slot, for example MTH", "type": "string" }
  },
  "required": ["dayOfWeek", "startTime", "endTime", "subject"]
}
```

## shifts

Fields: tutor_uid, term.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "Shift",
  "description": "A tutor's shift record for a term",
  "type": "object",
  "properties": {
    "tutor_uid": { "description": "uid of the tutor", "type": "string" },
    "term": { "description": "Academic term, for example Fall 2026", "type": "string" }
  },
  "required": ["tutor_uid", "term"]
}
```

## scheduled_notifications

Fields: user_ref (reference to users), course_code, scheduled_time, notification_sent. The sendScheduledUserAlerts function sends the notification when scheduled_time has passed and notification_sent is false, then sets notification_sent to true.

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "ScheduledNotification",
  "description": "A reminder waiting to be sent to a user",
  "type": "object",
  "properties": {
    "user_ref": { "description": "Reference to the user document (users/{uid})", "type": "string" },
    "course_code": { "description": "Course the reminder is about", "type": "string" },
    "scheduled_time": { "description": "When to send the reminder", "type": "string", "format": "date-time" },
    "notification_sent": { "description": "True once the push notification was sent", "type": "boolean" }
  },
  "required": ["user_ref", "course_code", "scheduled_time", "notification_sent"]
}
```

## drop_in_analytics

Fields: name, student_id, class_code, status, checked_in_time, signed_out_time, user_ref, role (EnumRole), subject. Reception check-in and sign-out (US12) write one record here for each visit. Live capacity on the reception screen (for example MTH 2 of 3) is the count of students currently checked in for a subject compared with its maximum. Where the maximum is stored (for example a field on courses) is not in the GitHub export, so confirm it in FlutterFlow.

Example document:

```json
{
  "name": "Maya Rodriguez",
  "student_id": "100682199",
  "class_code": "MTH 141",
  "status": "checked_in",
  "checked_in_time": "2026-11-18T15:42:00Z",
  "signed_out_time": null,
  "user_ref": "users/Zk3p9XqLm2VhT7aBcD4eFgHiJ5k1",
  "role": "student",
  "subject": "MTH"
}
```

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "DropInAnalytics",
  "description": "Schema for documents in the drop_in_analytics collection",
  "type": "object",
  "properties": {
    "name": { "description": "Student name", "type": "string" },
    "student_id": { "description": "URI student ID", "type": "string" },
    "class_code": { "description": "Course the student came for", "type": "string" },
    "status": { "description": "State of the visit", "type": "string" },
    "checked_in_time": { "description": "When reception checked the student in", "type": "string", "format": "date-time" },
    "signed_out_time": { "description": "When the student signed out, empty while still in", "type": ["string", "null"], "format": "date-time" },
    "user_ref": { "description": "Reference to the student's user document", "type": "string" },
    "role": { "description": "Role of the person checked in (EnumRole)", "enum": ["student", "tutor", "receptionist", "administrator"] },
    "subject": { "description": "Subject of the course, for example MTH", "type": "string" }
  },
  "required": ["name", "student_id", "class_code", "status", "checked_in_time", "user_ref", "role"]
}
```

To confirm in FlutterFlow: the full list of status values (the example uses checked_in). The repository's firestore.rules has no entry for drop_in_analytics, and the live rules differ from the repository copy (see [Backend Services](https://github.com/A-Teh/AEC-Connect/wiki/Backend-Services)). The collection is defined on the US12 FlutterFlow branch and is not in the GitHub main export yet.
