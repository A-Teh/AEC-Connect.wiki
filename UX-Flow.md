# UX Flow

## Purpose

This section describes how a person moves through AEC Connect: which screens exist, what each one shows, and how users get from one screen to the next. There are two sides to the app, the student screens and the reception screens. The screenshots are taken from the running app. The screen flow below is a diagram, followed by the same flow as a table.

## Screens

### Sign-up screen: AccountCreation

<img src="images/screens/01-account-creation.png" width="220">

- Fields: URI Email, Password, Confirm Password.
- Rules: the email must end in @uri.edu, the password needs at least 8 characters, and both passwords must match. Errors appear under the field.
- "Sign in with URI SSO" signs in with Google. See the note below.

> ⚠️ **Fix not merged yet ([#61](https://github.com/A-Teh/AEC-Connect/issues/61)):** the button failed because the app's web domains were not authorized in Firebase Authentication. They were added on December 8, 2026. On main, the button still goes straight to the dashboard, skipping ProfileSetup and the sign-up events, and accepts any Google account. The fix will sign out non-@uri.edu accounts with "Please use your @uri.edu account", send returning users (phone number already saved) to the dashboard, and send new users to ProfileSetup. It has not been tested end to end.
- The "Log In" link opens UserLogin. The footer shows the AEC location (Library, Ground Floor).

### Log-in screen: UserLogin

<img src="images/screens/02-user-login.png" width="220">

- Fields: URI Email and Password.
- The heading text is controlled by Remote Config, so different users can see different headings during an A/B test.
- "Create Account" opens AccountCreation.

### Profile setup: ProfileSetup

<img src="images/screens/03-profile-setup.png" width="220">

- Fields: name, major, academic year, student ID, phone number (used for notifications), and up to 3 courses the student wants tutoring for. Courses are searched and added from the URI catalog.
- "Save Profile" stores the data in the user's student_information.
- "Log Out" returns the user to UserLogin.
- "Switch to Receptionist View" at the top opens the reception screens.
- After the first sign-in, the ease-of-sign-up rating sheet appears here. The app rating sheet appears here every 10th log-in.

### Course dashboard (Golden Path): DropInDashboard

<img src="images/screens/04-dashboard.png" width="220">

- "Find Your Course" search box (for example mth141) and subject filter chips (for example My Courses, MTH, CHM, CSC).
- "Active Tutoring Sections" is a list of course cards.
- A card shows the course code and title, a green Available Now or red Currently Unavailable badge, the tutors on shift, and "Next Available:" (for example "Tomorrow 12:00 PM").
- When no tutor is working, the card offers Notify Me. The student gets a push notification when the course is covered.
- Tapping a tutor name opens TutorCompetency. The profile icon opens ProfileSetup.

### Tutor profile: TutorCompetency

<img src="images/screens/08-tutor-profile.png" width="220">

- Shows the tutor's name, status, bio, and "Subject Competencies" chips.
- The back arrow returns to the dashboard.

### Course page with related tutors (US5): CoursePage

<img src="images/screens/05-course-page-tutor-on-shift.png" width="220"> <img src="images/screens/06-course-page-no-tutor.png" width="220"> <img src="images/screens/07-course-page-related-tutors.png" width="220">

- Shows the tutors on shift for one course.
- When no tutor on shift covers the course, the page shows "No tutor is currently on shift for this course".
- The "Find a Tutor with Related Experience" button asks the AI agent for tutors with related experience. Each card shows the tutor's name, the related course (for example "Related Experience: MTH 101") and the time left on their shift (for example "1 hr 31 min left on shift").
- If the AI takes longer than 3 seconds, the student is told to check with reception.
- In the A/B test variation the suggestions appear automatically with no tap.

### Reception check-in: CheckIn (US12)

<img src="images/screens/10-check-in.png" width="220">

- Two tabs: Student Drop-In and Tutor Shift.
- "Subjects right now" shows live capacity for each subject as a count out of its maximum. For example MTH is 2 of 3 (two students being helped, room for one more), CSC is 2 of 2 (full), and PHY is closed. A Manage link opens the Classes screen.
- A search box finds a student by name or student ID. Choosing a student checks them in.
- "Active selection" and "Recent check-ins" list who is in. Each recent check-in has a Sign Out button.
- A Today counter tracks how many students came in.
- Each check-in or sign-out is stored in drop_in_analytics.

### Reception open and close: CloseOpenClasses (US12)

<img src="images/screens/09-classes.png" width="220">

- Titled "Classes". Filter chips: All, Open, Closed.
- Each subject (EGR, MTH, and so on) has a switch that opens or closes the whole subject. Under it, each course (MTH 101, MTH 103, MTH 111) has its own switch and shows how many students are in session.
- Students see the result on their dashboard.
- Bottom navigation switches between Classes and Check In.

## App screen flow

![Screen flow: how users move between AEC Connect screens](images/ux-screen-flow.svg)

The same flow as a table:

| From screen | Action | To screen |
| --- | --- | --- |
| App opens | Not logged in | AccountCreation |
| App opens | Logged in | DropInDashboard |
| AccountCreation | Create Account succeeds | ProfileSetup |
| AccountCreation | Sign in with URI SSO | DropInDashboard (on main; changes with #61, see the note above) |
| AccountCreation | Log In link | UserLogin |
| UserLogin | Log In succeeds | ProfileSetup |
| UserLogin | Create Account link | AccountCreation |
| ProfileSetup | Save Profile | DropInDashboard |
| ProfileSetup | Log Out | UserLogin |
| ProfileSetup | Switch to Receptionist View | CheckIn |
| DropInDashboard | Profile icon | ProfileSetup |
| DropInDashboard | Tap a tutor name on a course card | TutorCompetency |
| DropInDashboard | Open a course (US5) | CoursePage |
| CoursePage | Find a Tutor with Related Experience | Related tutors list |
| TutorCompetency | Back | DropInDashboard |
| CheckIn | Manage | CloseOpenClasses |
| CheckIn and CloseOpenClasses | Bottom navigation | Each other |

### Reading the flow

1. A new user lands on AccountCreation, creates an account, and fills in ProfileSetup. Saving the profile opens the dashboard.
2. A returning user who is already logged in goes straight to the dashboard.
3. A returning user who is logged out chooses "Log In", then goes to ProfileSetup or the dashboard depending on the app state.
4. From the dashboard a student can open a tutor profile, open a course, join a queue, or tap Notify Me.
5. A receptionist switches to the reception view from the profile screen, checks students in and out, and opens or closes subjects.

CoursePage, the related tutors list, CheckIn and CloseOpenClasses belong to US5 and US12 and live on FlutterFlow branches, not yet in the GitHub main export. The arrows into and between the reception screens come from the project slides, so confirm them in FlutterFlow. Every other arrow comes from the navigation calls in lib/pages.
