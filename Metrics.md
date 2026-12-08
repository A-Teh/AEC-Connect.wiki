# Metrics

## Metrics description: HEART framework

AEC Connect measures success with Google's HEART framework: Happiness, Engagement, Adoption, Retention, and Task Success. The full framework write-up (goals, signals and metrics for each letter) is in the team's HEART framework slide deck: https://docs.google.com/presentation/d/1aIRUE6p3X9w-oz-sIxOUvxXxDA6SD8Hn0sHVSDabCdk/edit?usp=sharing

| HEART letter | Question we ask | Metric in AEC Connect |
| --- | --- | --- |
| Happiness | Do students find the app easy and useful? | Ease-of-sign-up rating (Metric 3), app rating |
| Engagement | Do students use the core feature often? | Average daily queue check-ins per active user (Metric 1) |
| Adoption | Do new students finish creating an account? | Sign-up completion rate (Metric 2) |
| Retention | Do students come back? | Day-1 and Day-7 return rate for each A/B variant |
| Task Success | Do students find help for their course? | Related-tutor conversion rate (Metric 4), closed-section queue joins |

## Metrics collection

This section was formerly METRICS.md in the repository. All metrics are collected with Firebase Analytics (Google Analytics 4) custom events, plus a few values saved on each user's Firestore document.

### Metric 1: Average daily queue check-ins per active user (Engagement)

- What it measures: how actively students use the core tutoring feature.
- How it is collected: the custom event join_dropin_queue is logged each time a student joins a queue. In Google Analytics, divide the daily count of join_dropin_queue by the total daily active users.

### Metric 2: Sign-up completion rate (Adoption, primary)

- What it measures: how many students who start sign-up actually finish it.
- How it is collected: the event sign_up_start is logged when the sign-up screen opens, and sign_up is logged when an account is created. In Google Analytics, divide sign_up by sign_up_start for each A/B variant.

### Metric 3: Ease-of-sign-up rating (Happiness)

- What it measures: how easy students found it to get started.
- How it is collected: after a user's first successful sign-in, a one-time 1 to 5 prompt asks "How easy was it to get started?". The answer is saved on the user's Firestore document and also logged as an event. The ratings are averaged for each variant. A boolean on the user document makes sure the prompt never appears twice.
- Where it is stored: users/{uid}.metrics_information.SIGN-IN_auth_ease_rating (rating) and SIGN-IN_rating_shown (shown flag). The original METRICS.md calls these auth_ease_rating and rating_shown. The names stored in Firestore are the SIGN-IN_ prefixed ones, so use those when you query.

### Metric 4: Related-tutor conversion rate (Task Success, primary)

- What it measures: how many students who would otherwise find no tutor for their course get help from a tutor with related experience.
- How it is collected: the event no_direct_tutor_view is logged when a course page loads with no tutor on shift for that course. The event join_dropin_queue is logged with the parameter is_adjacent_match set to true when a student joins a related-experience tutor's queue. In Google Analytics, divide join_dropin_queue where is_adjacent_match is true by no_direct_tutor_view, for each variant.

## Event reference

Events are logged with logFirebaseEvent (lib/backend/firebase_analytics/analytics.dart), which calls Firebase Analytics.

### Account events (user stories US1 and US2)

| Event | When it fires | Parameters |
| --- | --- | --- |
| auth_screen_view | The first auth screen appears (once per session) | variant |
| sign_up_start | The sign-up screen opens | variant |
| signup_start | The user starts typing in the sign-up form | variant |
| signup_failed | The sign-up form fails validation or Firebase returns an error | variant, error_code |
| signup_complete | Create Account succeeds | variant, seconds_since_first_screen, method (email) |
| sign_up | Standard Firebase sign-up event, logged after signup_complete | variant |
| login_start | The log-in screen opens | none |
| login_complete | Log-in succeeds | variant, method (email) |
| login | Standard Firebase log-in event | method (email), variant |

In main, the variant value is read from the Remote Config parameter signInHeaderText and kept in the app state variable sAuthVariantTemp. A US1 test on an authScreen parameter is designed in docs/ABTEST.md but not built on main.

### Queue and course events (US4 and US5)

| Event | When it fires | Parameters |
| --- | --- | --- |
| join_dropin_queue | A student joins a queue | course_code, is_closed_section, estimated_wait_time, tutor_id, is_adjacent_match |
| view_closed_course | A student views a course card at capacity | course_code |
| no_direct_tutor_view | "No tutor is currently on shift for this course" is shown | related_tutor_mode, course_code |
| related_tutors_requested | The AI agent is called | related_tutor_mode, course_code |
| related_tutors_shown | Related tutor suggestions are displayed | suggestion_count, latency_ms |
| related_tutor_selected | A student taps a suggested tutor | tutor_id, related_course, list_position |
| related_match_none | No related tutors are on shift | course_code |
| notify_me_tapped | A student taps "Notify Me When Available" | course_code |
| ai_match_unavailable | The AI did not answer within 3 seconds | course_code |

The sign-up and log-in events are present in the code in main. The queue and related-tutor events are defined in docs/ABTEST.md for the US4 and US5 branches.

### Values saved on the user document

| Field | Purpose |
| --- | --- |
| metrics_information.SIGN-IN_auth_variant | Variant seen, so results can be split by group |
| metrics_information.SIGN-IN_auth_ease_rating | Metric 3 |
| metrics_information.SIGN-IN_rating_shown | Prevents asking twice |
| metrics_information.times_authenticated | Number of log-ins, used for the periodic app rating |
| metrics_information.app_rating_latest, app_rating_history, app_rating_last_asked | App rating prompt |

## Where to see the results

1. Open the Firebase console for project aecap-560c5.
2. Go to Analytics, then Events, to see event counts.
3. Open the Google Analytics 4 property to build the ratios above in Explorations.
4. Go to Run, then A/B Testing, to see each experiment's goal and winner.
