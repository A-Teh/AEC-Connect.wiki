## Purpose

This page describes how people move through AEC Connect: what each screen contains, and which tap takes them where. Use it to find the page you need to change in FlutterFlow, and to check that a new screen fits the existing flow.

**Contents:** [Who uses which screens](#who-uses-which-screens) · [UX paths](#ux-paths) · [Screenshots](#screenshots) · [App screen flow](#app-screen-flow) · [Screen by screen](#screen-by-screen) · [Keeping this page current](#keeping-this-page-current)

## Who uses which screens

| User | Screens | Goal |
|---|---|---|
| **Student** | Drop-In Dashboard, Course Page, Tutor Profile, Profile Setup | Find out whether a tutor can help with their course right now, and if not, when one can or who has related experience |
| **Receptionist** | Classes, Check In, Profile Setup | Record who arrives and leaves, and open or close subjects and sections |
| **Administrator** | Admin page | **TBD:** manage tutors, courses and subjects. Due end of sprint |
| **Everyone, before signing in** | Account Creation, User Login | Get an account and sign in |

## UX paths

* **Starting point:** the app opens to **Account Creation** when no one is signed in, and straight to the **Drop-In Dashboard** when someone is.
* **Main flow:** a student signs up, fills in their profile and courses, then uses the dashboard to see which of their courses have a tutor on shift. They open a course for the tutors' names, or, if nobody covers it, for tutors with related experience.
* **Key interactions:** **Notify Me** sets a reminder for when a tutor is next available. A tutor chip opens that tutor's profile. Receptionists switch to the reception view to open and close classes and to check people in and out.

The four paths below cover almost all use of the app. Each filmstrip shows the real screens in order, labeled with the tap between them. Each table lists what the app does behind the scenes at every step, so you can find the code to change.

### Path 1 · First visit (new student)

![Path 1: Account Creation, then Profile Setup, then Drop-In Dashboard](images/paths/path-1-first-visit.png)

| Step | Screen | The user… | Behind the scenes |
|---|---|---|---|
| 1 | Account Creation | enters a URI email and password, then taps **Create Account** | Firebase Auth creates the account. FlutterFlow creates `users/{uid}`. Analytics logs `auth_screen_view`, `sign_up_start` and `signup_complete` |
| 2 | Profile Setup | fills in name, major, student ID and phone, adds courses, then taps **Save** | The form is validated first. Nothing is saved while a field shows an error. Then `users/{uid}` is updated and a "Profile saved" message appears |
| 3 | Drop-In Dashboard | sees their courses under **My Courses** | Streams `courses` for the student's courses. Each card shows `has_available_tutor`, the tutors on shift, or the next available time |

### Path 2 · Golden path (tutor on shift)

The shortest route to help, and the one the app is optimized for (US4).

![Path 2: Drop-In Dashboard, then Course Page with a tutor on shift](images/paths/path-2-golden-path.png)

| Step | Screen | The user… | Behind the scenes |
|---|---|---|---|
| 1 | Drop-In Dashboard | taps a course marked **Available Now** | `has_available_tutor` comes from the `updateCourseAvailability` Cloud Function, refreshed every 30 minutes and whenever a subject opens or closes |
| 2 | Course Page | sees which tutors are on shift for the course, then walks to the AEC | `getOnShiftTutors` finds the tutors whose shift covers now and whose `competencies` include the course. At the AEC, reception checks the student in (Path 4) |

### Path 3 · No tutor on shift (AI matching)

![Path 3: Drop-In Dashboard, then Course Page with no tutor, then related tutors](images/paths/path-3-no-tutor.png)

| Step | Screen | The user… | Behind the scenes |
|---|---|---|---|
| 1 | Drop-In Dashboard | sees **Currently Unavailable** with the next available time, then either taps **Notify Me** or opens the course | **Notify Me** creates a `scheduled_notifications` document. `sendScheduledUserAlerts` pushes the reminder when that time comes. The course card logs `no_direct_tutor_view` to Analytics |
| 2 | Course Page: no tutor | reads "No tutor is currently on shift for this course" and taps **Find a Tutor with Related Experience** | `getOnShiftTutors` found no on-shift tutor for this course, so the page shows the no-tutor state |
| 3 | Related tutors | sees on-shift tutors with related courses, why each is relevant, and how long they are on shift | `findRelatedTutors` gets the course title from the URI catalog, then asks our AI (Gemini, through Firebase AI Logic) to rank the on-shift tutors. If nobody fits, the page says so and offers **Notify Me When Available** |

### Path 4 · Receptionist shift

![Path 4: User Login, then Profile Setup, then Classes, then Check In](images/paths/path-4-reception.png)

| Step | Screen | The user… | Behind the scenes |
|---|---|---|---|
| 1 | User Login | logs in with a receptionist account | Firebase Auth. Analytics logs `login_start` and `login_complete` |
| 2 | Profile Setup | taps **Switch to Receptionist View** | The link only appears when `users.user_roles` contains `receptionist` |
| 3 | Classes | opens or closes a whole subject, or one section | `setOpenStatus` updates `subjects` or `courses.is_open` and logs an `opened` or `closed` record in `drop_in_analytics`. `onSubjectChanged` then reruns the availability update, so students' cards change within seconds |
| 4 | Check In | searches a student ID and checks the student in; later taps **Sign Out** ⚠️ *(how Sign Out is implemented is unverified; see [Architecture](Architecture#custom-actions))* | `checkInParticipant` writes a `checked_in` record and **Here now** goes up by one. **Sign Out** changes the record's status to `signed_out` and the count goes down. Check-ins left open from earlier days are signed out automatically when the page loads (`signOutEarlierDays`) |

**Side trip from any course card:** tap a tutor chip → **Tutor Profile** (bio and subject competencies) → back arrow → Dashboard.

## Screenshots

Screens from the current app, taken in FlutterFlow Test Mode. Real names, bios, student IDs and phone numbers are blurred, so only the layout and app text are shown.

> ⚠️ **May be out of date:** the related-tutor cards (screenshot 6) gained inner padding on the *US 12 - Check In* branch. Retake that screenshot once the branch is merged.

### Before sign-in

<table><tr><td align="center" valign="top"><img src="images/screens/01-account-creation.png" width="200" alt="1. Account Creation"><br><sub><b>1. Account Creation</b></sub></td><td align="center" valign="top"><img src="images/screens/02-user-login.png" width="200" alt="2. User Login"><br><sub><b>2. User Login</b></sub></td></tr></table>

### Students

<table><tr><td align="center" valign="top"><img src="images/screens/04-dashboard.png" width="200" alt="3. Drop-In Dashboard"><br><sub><b>3. Drop-In Dashboard</b></sub></td><td align="center" valign="top"><img src="images/screens/05-course-page-tutor-on-shift.png" width="200" alt="4. Course Page: tutor on shift"><br><sub><b>4. Course Page: tutor on shift</b></sub></td><td align="center" valign="top"><img src="images/screens/06-course-page-no-tutor.png" width="200" alt="5. Course Page: no tutor"><br><sub><b>5. Course Page: no tutor</b></sub></td><td align="center" valign="top"><img src="images/screens/07-course-page-related-tutors.png" width="200" alt="6. Course Page: related tutors (AI)"><br><sub><b>6. Course Page: related tutors (AI)</b></sub></td></tr></table>
<table><tr><td align="center" valign="top"><img src="images/screens/08-tutor-profile.png" width="200" alt="7. Tutor Profile"><br><sub><b>7. Tutor Profile</b></sub></td><td align="center" valign="top"><img src="images/screens/03-profile-setup.png" width="200" alt="8. Profile Setup"><br><sub><b>8. Profile Setup</b></sub></td></tr></table>

* **Drop-In Dashboard:** each card shows **Available Now** with the tutors on shift, or **Currently Unavailable** with the next available time and **Notify Me**. The chips filter by subject.
* **Course Page** has three states: tutors on shift, no tutor on shift, and the related-experience tutors our AI suggests after **Find a Tutor with Related Experience** is tapped.

### Receptionists

<table><tr><td align="center" valign="top"><img src="images/screens/09-classes.png" width="200" alt="9. Classes (a subject expanded)"><br><sub><b>9. Classes (a subject expanded)</b></sub></td><td align="center" valign="top"><img src="images/screens/10-check-in.png" width="200" alt="10. Check In"><br><sub><b>10. Check In</b></sub></td></tr></table>

* **Classes:** the subject switch opens or closes every section in that subject. Each section has its own switch and an "in session" count.
* **Check In:** **Here now** counts the people currently checked in. *Student Drop-In* and *Tutor Shift* switch between the two check-in forms.

## App screen flow

Each arrow is labeled with the tap that moves the user to the next screen. The colored bar on each screen shows who uses it.

![Screen flow: how users move between AEC Connect screens](images/ux-screen-flow.svg)

## Screen by screen

| # | Screen | FlutterFlow page | Reached from | Leads to |
|---|---|---|---|---|
| 1 | Account Creation | `AccountCreation` | App start, when not signed in · *Sign Up* on User Login | **Create Account** → Profile Setup · **Log In** → User Login · **Sign in with URI SSO** signs in with Google *(no navigation step is attached; see the note below)* |
| 2 | User Login | `UserLogin` | **Log In** on Account Creation · **Log Out** on Profile Setup | **Log In** → Profile Setup · **Sign Up** → Account Creation |
| 3 | Profile Setup | `ProfileSetup` | After sign-up or log-in · avatar on Dashboard or Classes | **Save** → Dashboard (only if every field is valid) · **Switch to Receptionist View** → Classes (receptionists only) · **Log Out** → User Login |
| 4 | Drop-In Dashboard | `DropInDashboard` | App start, when signed in · **Save** on Profile Setup | course card → Course Page · tutor chip → Tutor Profile · avatar → Profile Setup |
| 5 | Course Page | `CoursePage` (param `courseCode`) | course card on Dashboard | back → Dashboard. **Find a Tutor with Related Experience** and **Notify Me When Available** stay on this page |
| 6 | Tutor Profile | `TutorCompetency` | tutor chip on a course card | back arrow → Dashboard |
| 7 | Classes | `CloseOpenClasses` | **Switch to Receptionist View** · *Classes* tab | *Check In* tab → Check In · avatar → Profile Setup. Open and close actions show a dialog, not a new screen |
| 8 | Check In | `CheckIn` | *Check In* tab | *Classes* tab → Classes. Checking someone in opens a bottom sheet on this screen |

### Pop-ups and in-page states

These change what is on screen without navigating, so they don't appear in the flow chart:

* **Check In:** the check-in bottom sheet (`CheckInPopup`), the *Student Drop-In* / *Tutor Shift* tabs (`CheckInTabs`), and the confirmation toast.
* **Classes:** the close-section dialog (`CloseSectionPopup`) and the *All / Open / Closed* filter. *Closed* shows "No closed subjects right now" when nothing is closed.
* **Course Page:** the "No tutor is currently on shift for this course" state, the loading state while related tutors are found, and the "No tutors with related experience are on shift right now" state.
* **After the first sign-in:** the one-time ease-of-sign-up rating sheet (`EaseRatingSheet`), and later the app rating sheet (`AppRatingSheet`).

> ⚠️ **Unverified:** the **Sign in with URI SSO** button signs in with Google but has no navigation step attached, so where the user lands depends on the router. Confirm this in Test Mode, then update the table and the flow chart.

## Keeping this page current

* **Screenshots** live in this wiki's `images/screens/` folder, and the path filmstrips in `images/paths/`. To update one, take it in FlutterFlow Test Mode, add it to `tools/redact_screens.py` with the boxes to blur, run `python tools/redact_screens.py <capture folder>`, check the result by eye, rebuild the filmstrips with `python tools/build_ux_paths.py`, and commit.
* **The flow chart** (`images/ux-screen-flow.svg`) is generated by `tools/build_ux_diagrams.py`. Edit the `NODES` and the `edge(...)` calls, re-run the script, and commit the new SVG with this page.

When the admin page ships, add its screenshot and replace the dashed **TBD** box in the flow chart.
