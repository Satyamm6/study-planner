# study-planner
**A web app that helps students organise subjects, track deadlines and study time, and decide what to study next.**
# Study Planner
#### Video Demo: https://youtu.be/CGOVaoS9NUY
#### Description:

I built Study Planner for my CS50x final project because I kept losing track of assignments, deadlines, and how much time I actually spent studying across different classes. Instead of splitting things between notes and a spreadsheet, I wanted one simple web app where I can log in, add my subjects, add tasks with due dates, mark them done, log study sessions in minutes, and see what needs attention next.

**Features**

- Accounts: users can register, log in and log out. Passwords are stored as hashes, not as plain text.
- Subjects: each user keeps their own list of subjects.
- Tasks: a task belongs to a subject, can have a deadline, and can be switched between done and not done.
- Study sessions: the user records a date and the number of minutes studied for a subject.
- Dashboard: it shows the number of subjects, the number of open tasks and the total study minutes, along with a "What should I study today?" card.

**How it is used**

A new user first creates an account. After that, they add subjects such as CS50 or Mathematics. They can then add tasks under a subject and give them deadlines. After studying, they log the date and minutes. The dashboard updates after each action, so the user can see pending work and total effort in one place.

**Technology**

The app uses Python and Flask for the server, SQLite for the database, the CS50 SQL library for queries, Flask-Session for login sessions, Werkzeug for password hashing, and HTML, CSS and Jinja for the pages.

**Files**

`app.py` contains the whole server side of the application. The `/register` route validates the form, hashes the password and creates the user. The `/login` route compares the typed password with the stored hash, and `/logout` clears the session. The `/` route loads the logged-in user's subjects, tasks and study sessions, chooses the suggested task and displays the dashboard. The `/subjects` route adds a subject. The `/tasks` route adds a task after checking that the chosen subject belongs to the user. Another route toggles a task between done and not done. The `/sessions` route checks that the minutes are a positive whole number and saves the study session.

`schema.sql` creates the four database tables and links them with foreign keys.

`planner.db` is the SQLite database where the data is stored.

`templates/index.html` is the dashboard. It contains the summary cards, the suggestion card, and the forms and lists for subjects, tasks and study sessions.

`templates/login.html` contains the login form and shows an error if the details are wrong.

`templates/register.html` contains the registration form and shows errors such as passwords not matching or a username already being taken.

**Database design**

There are four tables. `users` stores a unique username and a password hash. `subjects` stores each subject with the ID of its owner. `tasks` stores a title, deadline, done status and subject ID. `sessions` stores a date, minutes and subject ID. One user can have many subjects, and one subject can have many tasks and sessions. This avoids repeating the user's details in every row.

**Design choices**

I chose Flask because I had already used it in the CS50 Finance problem set. I chose SQLite because it is simple, needs no separate database server and is enough for a small project. Study time is stored in minutes so that only whole numbers are
