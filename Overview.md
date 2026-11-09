# AEC Connect — Project Overview

_As of November 9, 2026_

## Project name

**AEC Connect**, registered in Firebase as **AEC Direct**.

## Purpose

AEC Connect helps University of Rhode Island students get drop-in tutoring from the Academic Enhancement Center (AEC, Library Ground Floor) without guessing who is on shift.

- **Find help fast:** show, for each course, whether a tutor is working now and when one is next available.
- **Cut the wait:** let students join a drop-in queue from their phone instead of in person.
- **Widen the match:** when no tutor covers a course, point students to tutors with related experience.
- **Measure what works:** track sign-up, queue use and satisfaction in Google Analytics, and A/B test the sign-in screen.

## Brief description

AEC Connect is a mobile and web app for booking drop-in tutoring at URI's AEC. Students sign up with their URI email, set up a profile, then search a dashboard of course cards. Each card shows whether a tutor is available now, the next opening, and a Join Queue button. Tutors have profile pages listing their subject competencies. The app is built in FlutterFlow on a Firebase backend, with analytics and an A/B test on the sign-in heading built in.

## Main features

| Feature | What it does | Status |
| --- | --- | --- |
| Account sign-up and log-in | URI email + password, plus a URI SSO button; log out from Profile Setup | Working |
| Profile setup | Students fill in their profile after first sign-in | Working |
| Course dashboard | "Find Your Course" search and subject filter chips over course cards | Working |
| Tutor availability | Each card shows who is on shift now and the next available time | Working |
| Join Queue | Joins a course's drop-in queue | Records the tap only; real queue not built yet |
| Tutor profiles | Tutor page with bio and subject competencies | Working |
| In-app ratings | Ease-of-sign-up rating after first sign-up; app rating every 10th login | Working |
| Analytics metrics | Sign-up funnel, logins, queue check-ins, no-tutor views, related-tutor joins, ratings | Working (verified in GA4) |
| Sign-in A/B test | Heading "Let's get started!" vs "Welcome Back", split by Firebase A/B Testing | Wired up on `br_US7_Metrics_ABTest`; experiment covers Android only |

## Technologies used

| Layer | Technology | Used for |
| --- | --- | --- |
| App framework | Flutter / Dart, built in FlutterFlow | UI, pages, components, action flows; custom actions and functions in Dart |
| Platforms | Android, iOS, Web | Web build hosted on flutterflow.app |
| Authentication | Firebase Authentication | Email sign-up and log-in |
| Database | Cloud Firestore | `users` (with `metrics_information`), `courses`, `tutors` + `availability`, `shifts` |
| Course data | External URI course API | Course descriptions on each card |
| Analytics | Google Analytics 4 via Firebase Analytics | Custom events, user properties and metrics |
| Experiments | Firebase Remote Config + A/B Testing | `signInHeaderText` heading test |
| Other Firebase services | Cloud Messaging, Performance Monitoring, Cloud Functions, Storage | Notifications, performance tracking, backend calls, file uploads |
| Version control | FlutterFlow branches | Feature branches (e.g. `br_US7_metrics`) merged into `main` |
