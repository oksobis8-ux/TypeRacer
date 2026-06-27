# TypeRacer — Typing Speed Test

#### Video Demo: <https://youtu.be/VGrI65R1Ink>

#### Description:

TypeRacer is a web-based typing speed test application built with Python (Flask),
SQLite, JavaScript, HTML, and CSS. The project allows users to test and improve
their typing speed and accuracy through multiple game modes, difficulty levels,
and visual themes. Users can save their scores to a global leaderboard and compete
with others for the highest WPM (words per minute) score.

The idea behind TypeRacer came from popular typing test websites like Monkeytype
and Typeracer. I wanted to build my own version from scratch, implementing all the
core mechanics myself — real-time character-by-character feedback, WPM calculation,
accuracy tracking, and a persistent leaderboard — rather than relying on third-party
APIs or pre-built components. This made the project both technically challenging and
genuinely useful as a tool for anyone looking to improve their typing.

## Features

- **Three game modes:** Normal (30 words), Timed (60 seconds), and Words (50 words)
- **Three difficulty levels:** Easy (common short words), Medium (everyday vocabulary),
  Hard (longer, more complex words)
- **Three visual themes:** Dark, Light, and Retro (green-on-black terminal style)
- **Real-time feedback:** Each character turns green when typed correctly and red when
  typed incorrectly, with the current character highlighted in yellow
- **Live statistics:** WPM, accuracy, error count, and elapsed time update in real time
  as the user types
- **Progress bar:** A visual indicator showing how far through the text the user has
  typed
- **Global leaderboard:** Users can save their scores by entering a name, and scores
  are stored persistently in a SQLite database
- **Personal best tracking:** The result page shows the user's personal best WPM for
  that name alongside their global rank

## File Structure and Descriptions

### `app.py`

This is the main Flask application file and the heart of the backend. It handles all
routing, database interaction, and text generation logic. The application uses the
CS50 SQL library to interact with a SQLite database. On startup, it creates the
`scores` table if it does not already exist, so the application is self-initializing
and requires no manual database setup.

The routes are as follows: `/` renders the home page where users select their mode,
difficulty, and theme. `/test` receives the selected options as URL query parameters,
generates a random text passage using the appropriate word list, and renders the test
page. `/save_score` is a POST endpoint that receives JSON data from the frontend and
inserts a new score record into the database. `/result` renders the results page,
querying the database for the user's personal best and their global rank. `/leaderboard`
renders the leaderboard page, optionally filtering scores by game mode.

### `templates/layout.html`

This is the base Jinja2 template that all other templates extend. It includes the
Bootstrap CSS and JavaScript CDN links, the site's navigation bar (with links to Home
and Leaderboard), a footer, and `{% block %}` sections for the title, main content,
and page-specific scripts. Using a shared layout avoids repetition and ensures a
consistent look across all pages.

### `templates/index.html`

The home page where users configure their test before starting. It contains three
groups of buttons for selecting mode, difficulty, and theme. JavaScript on this page
handles the button group toggle logic (only one button active at a time per group)
and applies the selected theme immediately to the page body so the user can preview
it before starting. The selected options are passed to the `/test` route as URL
query parameters when the user clicks "Start Typing."

### `templates/test.html`

The main typing test page. It displays a stats bar at the top (WPM, accuracy, time,
errors), the text to be typed as individual `<span>` elements (one per character),
a text input field, and a progress bar. Each character span has a `data-char`
attribute containing the expected character, which the JavaScript uses for comparison.
The page also includes hidden input fields that carry the mode, difficulty, theme,
and full text values to the JavaScript without exposing them as visible UI elements.

### `templates/result.html`

The results page shown after a test is completed. It displays the user's WPM,
accuracy, personal best, and global rank in a card layout. It also includes a form
where the user can enter their name and save their score to the leaderboard via a
`fetch()` call to the `/save_score` endpoint. The page uses Jinja2 template variables
to populate the stats that were passed from the Flask route as URL query parameters.

### `templates/leaderboard.html`

The global leaderboard page, which displays the top 20 scores in a table sorted by
WPM in descending order. The top three entries are highlighted in gold, silver, and
bronze respectively. Users can filter the leaderboard by game mode using a button
group at the top of the page.

### `static/styles.css`

The main stylesheet for the entire application. It uses CSS custom properties
(variables) to implement the three visual themes (dark, light, retro). Each theme
is applied by setting a class on the `<body>` element (`theme-dark`, `theme-light`,
`theme-retro`), and all color values throughout the stylesheet reference these
variables. This approach makes theme switching instant and consistent without
requiring separate stylesheets. The file also includes responsive styles for mobile
devices using media queries.

### `static/script.js`

The core JavaScript file that powers the typing test. It listens to the user's
input in real time, compares each typed character to the expected character, and
applies the appropriate CSS class (`correct`, `incorrect`, or `current`) to each
character span. It calculates WPM using the standard formula of characters typed
divided by five (the average word length) divided by elapsed time in minutes. It
also handles three different timer behaviors: a stopwatch for Normal and Words modes,
and a countdown for Timed mode. When the test ends (either by completing the text
or by the timer reaching zero), it redirects to the result page with the final
stats encoded as URL parameters.

### `requirements.txt`

Lists the Python packages required to run the application: `flask`, `cs50`, and
`flask-session`. Anyone cloning or downloading the project can install all
dependencies with a single `pip install -r requirements.txt` command.

## Design Decisions

One design decision I debated was whether to require user registration and login.
I ultimately decided against it because a typing test is the kind of tool people
want to use instantly, without the friction of creating an account. Instead, users
simply enter their name when saving a score. This keeps the experience fast and
accessible while still allowing persistent score tracking via the leaderboard.

Another decision was how to pass data between the test page and the result page.
I chose to encode the final WPM and accuracy as URL query parameters in the redirect
from JavaScript, rather than using Flask sessions or a POST request. This keeps the
result page stateless and bookmarkable, and avoids the complexity of managing
server-side session data for what is essentially a read-only display page.

For the theme system, I considered using separate CSS files for each theme, but
decided CSS custom properties (variables) scoped to a body class were a cleaner
solution. It requires only one stylesheet and makes it trivial to add new themes
in the future by defining a new set of variable values.

## How to Run

1. Install dependencies: