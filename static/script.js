document.addEventListener('DOMContentLoaded', function () {

    // Get elements
    const textDisplay = document.getElementById('text-display');
    const typingInput = document.getElementById('typing-input');
    const wpmDisplay = document.getElementById('wpm-display');
    const accuracyDisplay = document.getElementById('accuracy-display');
    const timerDisplay = document.getElementById('timer-display');
    const errorsDisplay = document.getElementById('errors-display');
    const progressBar = document.getElementById('progress-bar');
    const restartBtn = document.getElementById('restart-btn');

    // If not on test page, exit
    if (!textDisplay || !typingInput) return;

    // Get hidden values
    const mode = document.getElementById('mode').value;
    const difficulty = document.getElementById('difficulty').value;
    const fullText = document.getElementById('full-text').value;

    // State
    let chars = textDisplay.querySelectorAll('.char');
    let words = textDisplay.querySelectorAll('.word');
    let currentIndex = 0;
    let errors = 0;
    let totalTyped = 0;
    let startTime = null;
    let timerInterval = null;
    let timeLeft = 60;
    let testFinished = false;
    let visibleWordCount = 5;

    // Highlight first char
    if (chars.length > 0) {
        chars[0].classList.add('current');
    }

    // Hide words beyond visibleWordCount initially
    function updateVisibleWords() {
        const allElements = textDisplay.children;
        let wordCount = 0;
        for (let i = 0; i < allElements.length; i++) {
            if (allElements[i].classList.contains('word')) {
                if (wordCount < visibleWordCount) {
                    allElements[i].style.display = 'inline-block';
                    // Also show the space after this word if it exists
                    if (i + 1 < allElements.length && allElements[i + 1].classList.contains('space')) {
                        allElements[i + 1].style.display = 'inline-block';
                    }
                } else {
                    allElements[i].style.display = 'none';
                    // Also hide the space after this word if it exists
                    if (i + 1 < allElements.length && allElements[i + 1].classList.contains('space')) {
                        allElements[i + 1].style.display = 'none';
                    }
                }
                wordCount++;
            }
        }
    }
    updateVisibleWords();

    // Focus input on load
    typingInput.focus();

    // Click anywhere to focus input
    document.addEventListener('click', function () {
        typingInput.focus();
    });

    // Main typing handler
    typingInput.addEventListener('input', function () {
        if (testFinished) return;

        const typedValue = typingInput.value;
        const typedChar = typedValue[typedValue.length - 1];

        // Start timer on first keypress
        if (!startTime) {
            startTime = new Date();
            if (mode === 'timed') {
                startCountdown();
            } else {
                startStopwatch();
            }
        }

        // Handle backspace (input value shorter than currentIndex)
        if (typedValue.length < currentIndex) {
            // Move back
            if (currentIndex > 0) {
                currentIndex--;
                chars[currentIndex].classList.remove('correct', 'incorrect', 'current');
                chars[currentIndex].classList.add('current');
                if (currentIndex + 1 < chars.length) {
                    chars[currentIndex + 1].classList.remove('current');
                }
            }
            updateStats();
            return;
        }

        // Compare typed char with expected char
        const expectedChar = chars[currentIndex].dataset.char;

        chars[currentIndex].classList.remove('current');

        if (typedChar === expectedChar) {
            chars[currentIndex].classList.add('correct');
        } else {
            chars[currentIndex].classList.add('incorrect');
            errors++;
        }

        totalTyped++;
        currentIndex++;

        // Highlight next char
        if (currentIndex < chars.length) {
            chars[currentIndex].classList.add('current');
        }

        // Update progress bar
        const progress = (currentIndex / chars.length) * 100;
        progressBar.style.width = progress + '%';

        // Update stats
        updateStats();

        // Update visible words - show more as user types
        const currentWordIndex = getCurrentWordIndex();
        if (currentWordIndex >= visibleWordCount - 2 && visibleWordCount < words.length) {
            visibleWordCount++;
            updateVisibleWords();
        }

        // Check if test is complete (normal and words modes)
        if (currentIndex >= chars.length && mode !== 'timed') {
            finishTest();
        }
    });

    // Get current word index based on current character index
    function getCurrentWordIndex() {
        let wordIndex = 0;
        let charCount = 0;
        for (let i = 0; i < words.length; i++) {
            const wordChars = words[i].querySelectorAll('.char');
            if (currentIndex >= charCount && currentIndex < charCount + wordChars.length) {
                return i;
            }
            charCount += wordChars.length;
        }
        return wordIndex;
    }

    // Update WPM and accuracy
    function updateStats() {
        if (!startTime) return;

        const elapsed = (new Date() - startTime) / 1000 / 60; // minutes
        const wordsTyped = currentIndex / 5; // standard: 5 chars = 1 word
        const wpm = elapsed > 0 ? Math.round(wordsTyped / elapsed) : 0;

        const accuracy = totalTyped > 0
            ? Math.round(((totalTyped - errors) / totalTyped) * 100)
            : 100;

        wpmDisplay.textContent = wpm;
        accuracyDisplay.textContent = accuracy + '%';
        errorsDisplay.textContent = errors;
    }

    // Stopwatch (normal + words mode)
    function startStopwatch() {
        let seconds = 0;
        timerInterval = setInterval(function () {
            seconds++;
            timerDisplay.textContent = seconds;
        }, 1000);
    }

    // Countdown (timed mode)
    function startCountdown() {
        timerInterval = setInterval(function () {
            timeLeft--;
            timerDisplay.textContent = timeLeft;
            if (timeLeft <= 0) {
                clearInterval(timerInterval);
                finishTest();
            }
        }, 1000);
    }

    // Finish test
    function finishTest() {
        if (testFinished) return;
        testFinished = true;

        clearInterval(timerInterval);
        typingInput.disabled = true;

        // Calculate final stats
        const elapsed = (new Date() - startTime) / 1000 / 60;
        const wordsTyped = currentIndex / 5;
        const finalWpm = elapsed > 0 ? Math.round(wordsTyped / elapsed) : 0;
        const finalAccuracy = totalTyped > 0
            ? Math.round(((totalTyped - errors) / totalTyped) * 100)
            : 100;

        // Redirect to result page
        setTimeout(function () {
            window.location.href = `/result?wpm=${finalWpm}&accuracy=${finalAccuracy}&mode=${mode}&difficulty=${difficulty}`;
        }, 800);
    }

    // Restart button
    restartBtn.addEventListener('click', function () {
        window.location.reload();
    });

});