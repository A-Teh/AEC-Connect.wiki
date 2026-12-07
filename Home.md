# AEC Connect: Developer Documentation

AEC Connect is a mobile and web app for the University of Rhode Island's Academic Enhancement Center (AEC). Students use it to see which courses have a drop-in tutor on shift right now. Reception staff use it to check people in and to open or close subjects. This wiki is for developers joining the project: read **Getting started** first, then the page for the area you are changing.

> ⚠️ **About the warnings in this wiki:** a block starting with **⚠️ Unverified** marks something that hasn't been checked against the live app or Firebase project. Confirm it before relying on it, then fix the text and delete the warning. Pages marked *(planned)* don't exist yet.

## Overview

| | |
|---|---|
| **Project name** | AEC Connect |
| **Course** | CSC 305, Software Engineering (305Soft) |
| **Repository** | [A-Teh/AEC-Connect](https://github.com/A-Teh/AEC-Connect) |
| **FlutterFlow project** | `a-e-c-direct-4n7onl` (main), with one branch per user story |
| **Firebase project** | `aecap-560c5` |

### Purpose

Students often walk to the AEC and find that no tutor on shift covers their course. AEC Connect's goals are to:

* show, live, which courses have a tutor on shift;
* point students to a tutor with *related* experience when no one covers their exact course;
* give reception one place to check students and tutors in and out, and to open or close subjects;
* collect drop-in data (who came, for what, and whether help was available) so the AEC can plan staffing.

### Brief description

A student signs up with a URI email, picks their courses, and lands on the **Drop-In Dashboard**. Each course card shows whether a tutor is on shift now and, if not, when one is next available. A course page lists the tutors on shift. If none match, it can ask **our AI** (built on Gemini) for tutors with related experience. Students can set an alert to be notified when a tutor becomes available. Reception staff use **Check In** to record arrivals, and **Classes** to open or close subjects and course sections.

### Main features

* **Live course availability:** a scheduled Cloud Function marks each course `has_available_tutor` from tutor shifts and competencies.
* **Course page:** the tutors on shift for a course, and the next time a tutor is available.
* **Related-tutor matching (AI):** our AI ranks on-shift tutors by how close their experience is to the student's course.
* **Course alerts:** push notifications through Firebase Cloud Messaging.
* **Reception check-in (US 12):** check students and tutors in and out, with a live "Here now" count.
* **Open and close classes:** reception closes a subject or one section, and every course card updates.
* **Profile setup:** phone number, student ID and courses, validated before saving.
* **Admin management (TBD):** an admin page for adding and editing tutors, courses and subjects. Due at the end of this sprint.

### Technologies used

| Layer | Technology |
|---|---|
| Frontend | FlutterFlow, Flutter, Dart 3 |
| Authentication | Firebase Authentication (email and password, Google) |
| Database | Cloud Firestore |
| Server code | Cloud Functions for Firebase (Node.js): Firestore trigger and scheduled jobs |
| Notifications | Firebase Cloud Messaging |
| AI | Firebase AI Logic (Gemini Developer API) |
| Experiments and metrics | Google Analytics for Firebase, Remote Config, A/B Testing |
| Other Firebase | App Check, Performance Monitoring, Storage |
| External API | URI course catalog (Kuali) |

> ⚠️ **Unverified:** the *Other Firebase* row and the Node.js runtime for Cloud Functions haven't been checked against the Firebase console or `pubspec.yaml`.

## Using this wiki

**Getting started**
* [Project Overview](Overview) is the original overview from November, including the GA4 and sign-in A/B test status. ⚠️ *It predates **Notify Me**; its Join Queue button has since been replaced.*
* [Development Setup](Development-Setup) explains how to get FlutterFlow, Firebase and the CLI working, and how branches are used. *(planned)*

**How the app is built**
* [Architecture](Architecture) shows how the app, Firebase and the Cloud Functions fit together.
* [UX Flow](UX-Flow) has screenshots, the main user paths and the screen-to-screen flow chart.
* [Database Schema](Database-Schema) covers every Firestore collection, its fields and its JSON Schema.

**Server side**
* [API Documentation](API-Documentation) covers the external APIs and Cloud Functions: inputs, outputs and authentication.
* [Backend Services](Backend-Services) covers Auth, Cloud Functions, security rules, analytics, Remote Config and A/B tests.

**Measuring the app**
* [Metrics](Metrics) maps the HEART framework to the events the app logs. *(planned)*

**Feature deep dives**
* [Check-In System](Check-In-System) explains how reception check-in, sign-out and the "Here now" count work. *(planned)*
