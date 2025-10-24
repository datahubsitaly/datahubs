// Game State
let gameState = {
    sessionId: null,
    currentScenario: null,
    level: null,
    timerInterval: null,
    startTime: null,
    injectShown: false
};

// Utility Functions
function showScreen(screenId) {
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });
    document.getElementById(screenId).classList.add('active');
}

function showLoading() {
    document.getElementById('loading-overlay').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loading-overlay').style.display = 'none';
}

async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json'
        }
    };

    if (data) {
        options.body = JSON.stringify(data);
    }

    const response = await fetch(endpoint, options);
    return await response.json();
}

function startTimer() {
    gameState.startTime = Date.now();
    gameState.timerInterval = setInterval(() => {
        const elapsed = Math.floor((Date.now() - gameState.startTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        document.getElementById('timer-display').textContent =
            `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
    }, 1000);
}

function stopTimer() {
    if (gameState.timerInterval) {
        clearInterval(gameState.timerInterval);
        gameState.timerInterval = null;
    }
}

// Event Listeners - Start Form
document.getElementById('start-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const playerName = document.getElementById('player-name').value.trim();
    const level = document.querySelector('input[name="level"]:checked')?.value;

    if (!playerName || !level) {
        alert('Per favore completa tutti i campi');
        return;
    }

    showLoading();

    try {
        const response = await apiCall('/api/start', 'POST', {
            player_name: playerName,
            experience_level: level
        });

        gameState.sessionId = response.session_id;
        gameState.level = level;

        hideLoading();

        // Load first scenario
        loadScenario();
    } catch (error) {
        hideLoading();
        alert('Errore nell\'avvio del gioco: ' + error.message);
    }
});

// Load Scenario
async function loadScenario() {
    showLoading();

    try {
        const scenario = await apiCall('/api/scenario/current');

        if (scenario.completed) {
            // Game completed
            loadFinalReport();
            return;
        }

        gameState.currentScenario = scenario;
        gameState.injectShown = false;

        if (scenario.level === 'pivello') {
            displayPivelloScenario(scenario);
        } else {
            displayAdvancedScenario(scenario);
            startTimer();

            // Schedule inject if applicable
            if (scenario.level === 'intermedio' || scenario.level === 'esperto') {
                scheduleInject();
            }
        }

        hideLoading();
    } catch (error) {
        hideLoading();
        alert('Errore nel caricamento dello scenario: ' + error.message);
    }
}

// Display Pivello Scenario
function displayPivelloScenario(scenario) {
    document.getElementById('scenario-number-pivello').textContent = scenario.number;
    document.getElementById('total-scenarios-pivello').textContent = scenario.total;
    document.getElementById('incident-type-pivello').textContent = scenario.tipo;
    document.getElementById('scenario-description-pivello').textContent = scenario.descrizione;
    document.getElementById('scenario-question-pivello').textContent = scenario.domanda || 'Cosa dovresti fare?';

    // Build options
    const optionsContainer = document.getElementById('options-container-pivello');
    optionsContainer.innerHTML = '';

    scenario.opzioni.forEach(option => {
        const optionDiv = document.createElement('div');
        optionDiv.className = 'option';

        const input = document.createElement('input');
        input.type = 'radio';
        input.name = 'pivello-option';
        input.id = `option-${option.index}`;
        input.value = option.index;

        const label = document.createElement('label');
        label.htmlFor = `option-${option.index}`;
        label.textContent = option.testo;

        optionDiv.appendChild(input);
        optionDiv.appendChild(label);
        optionsContainer.appendChild(optionDiv);

        // Enable submit button when option is selected
        input.addEventListener('change', () => {
            document.getElementById('submit-pivello').disabled = false;
        });
    });

    document.getElementById('submit-pivello').disabled = true;
    showScreen('scenario-screen-pivello');
}

// Display Advanced Scenario
function displayAdvancedScenario(scenario) {
    document.getElementById('scenario-number').textContent = scenario.number;
    document.getElementById('total-scenarios').textContent = scenario.total;
    document.getElementById('incident-type').textContent = scenario.tipo;
    document.getElementById('scenario-description').textContent = scenario.descrizione;

    // Display indizi
    const indiziList = document.getElementById('indizi-list');
    indiziList.innerHTML = '';

    if (scenario.indizi && scenario.indizi.length > 0) {
        scenario.indizi.forEach(indizio => {
            const li = document.createElement('li');
            li.textContent = indizio;
            indiziList.appendChild(li);
        });
    }

    // Reset form
    document.getElementById('actions-recognition').value = '';
    document.getElementById('actions-analysis').value = '';
    document.getElementById('actions-containment').value = '';
    document.getElementById('actions-mitigation').value = '';

    // Reset inject
    document.getElementById('inject-box').style.display = 'none';
    document.getElementById('inject-response').value = '';

    showScreen('scenario-screen-advanced');
}

// Schedule Inject
async function scheduleInject() {
    // Show inject after 2 minutes (or randomly between 1-3 minutes)
    const delay = (1 + Math.random() * 2) * 60 * 1000; // 1-3 minutes

    setTimeout(async () => {
        if (gameState.injectShown) return;

        try {
            const injectData = await apiCall('/api/inject');

            if (injectData.inject) {
                displayInject(injectData.inject);
            }
        } catch (error) {
            console.error('Error loading inject:', error);
        }
    }, delay);
}

// Display Inject
function displayInject(inject) {
    gameState.injectShown = true;

    document.getElementById('inject-description').textContent = inject.descrizione;
    document.getElementById('inject-box').style.display = 'block';

    // Scroll to inject
    document.getElementById('inject-box').scrollIntoView({ behavior: 'smooth' });
}

// Submit Pivello Answer
document.getElementById('submit-pivello').addEventListener('click', async () => {
    const selectedOption = document.querySelector('input[name="pivello-option"]:checked');

    if (!selectedOption) {
        alert('Seleziona una risposta');
        return;
    }

    showLoading();

    try {
        const response = await apiCall('/api/scenario/submit', 'POST', {
            selected_option: parseInt(selectedOption.value)
        });

        displayPivelloFeedback(response);
        hideLoading();
    } catch (error) {
        hideLoading();
        alert('Errore nell\'invio della risposta: ' + error.message);
    }
});

// Display Pivello Feedback
function displayPivelloFeedback(response) {
    const feedbackContent = document.getElementById('feedback-content');
    feedbackContent.innerHTML = '';

    const resultDiv = document.createElement('div');
    resultDiv.className = `feedback-result ${response.result.correct ? 'correct' : 'incorrect'}`;

    const title = document.createElement('h3');
    title.textContent = response.result.correct ? 'Risposta Corretta! ✓' : 'Risposta Errata ✗';
    resultDiv.appendChild(title);

    const score = document.createElement('div');
    score.className = 'score-display';
    score.textContent = `${response.result.score}/100`;
    resultDiv.appendChild(score);

    const explanation = document.createElement('div');
    explanation.className = 'feedback-text';
    explanation.innerHTML = `<p><strong>Spiegazione:</strong> ${response.result.explanation}</p>`;
    resultDiv.appendChild(explanation);

    feedbackContent.appendChild(resultDiv);

    // Show appropriate button
    if (response.is_last) {
        document.getElementById('next-scenario').style.display = 'none';
        document.getElementById('view-report').style.display = 'inline-block';
    } else {
        document.getElementById('next-scenario').style.display = 'inline-block';
        document.getElementById('view-report').style.display = 'none';
    }

    showScreen('feedback-screen');
}

// Submit Advanced Scenario
document.getElementById('submit-scenario').addEventListener('click', async () => {
    stopTimer();

    // Collect actions
    const actions = {
        riconoscimento: document.getElementById('actions-recognition').value.trim().split('\n').filter(a => a),
        analisi: document.getElementById('actions-analysis').value.trim().split('\n').filter(a => a),
        contenimento: document.getElementById('actions-containment').value.trim().split('\n').filter(a => a),
        mitigazione: document.getElementById('actions-mitigation').value.trim().split('\n').filter(a => a)
    };

    // Collect times
    const times = {
        riconoscimento: parseInt(document.getElementById('time-recognition').value) || 0,
        analisi: parseInt(document.getElementById('time-analysis').value) || 0,
        contenimento: parseInt(document.getElementById('time-containment').value) || 0,
        mitigazione: parseInt(document.getElementById('time-mitigation').value) || 0
    };

    // Validate
    if (Object.values(actions).every(arr => arr.length === 0)) {
        alert('Per favore descrivi le azioni per almeno una fase');
        startTimer();
        return;
    }

    showLoading();

    try {
        const response = await apiCall('/api/scenario/submit', 'POST', {
            actions: actions,
            times: times
        });

        displayAdvancedFeedback(response);
        hideLoading();
    } catch (error) {
        hideLoading();
        alert('Errore nell\'invio della risposta: ' + error.message);
    }
});

// Submit Inject
document.getElementById('submit-inject').addEventListener('click', async () => {
    const response = document.getElementById('inject-response').value.trim();

    if (!response) {
        alert('Per favore descrivi come gestiresti questo evento');
        return;
    }

    showLoading();

    try {
        const result = await apiCall('/api/inject/submit', 'POST', {
            response: response
        });

        // Show inject feedback
        alert(`${result.feedback}\n\nPunteggio: ${result.score}\n\nRisposta ideale: ${result.risposta_corretta}`);

        // Hide inject box
        document.getElementById('inject-box').style.display = 'none';

        hideLoading();
    } catch (error) {
        hideLoading();
        alert('Errore nell\'invio della risposta inject: ' + error.message);
    }
});

// Display Advanced Feedback
function displayAdvancedFeedback(response) {
    const feedbackContent = document.getElementById('feedback-content');
    feedbackContent.innerHTML = '';

    // Total Score
    const scoreDiv = document.createElement('div');
    scoreDiv.className = 'score-display';
    scoreDiv.textContent = `${response.result.total_score.toFixed(1)}/100`;
    feedbackContent.appendChild(scoreDiv);

    // Phase Scores
    const phasesDiv = document.createElement('div');
    phasesDiv.className = 'phase-scores';

    const phaseNames = {
        riconoscimento: 'Riconoscimento',
        analisi: 'Analisi',
        contenimento: 'Contenimento',
        mitigazione: 'Mitigazione'
    };

    for (const [phase, data] of Object.entries(response.result.scores)) {
        const card = document.createElement('div');
        card.className = 'phase-score-card';

        const title = document.createElement('h4');
        title.textContent = phaseNames[phase];
        card.appendChild(title);

        const score = document.createElement('div');
        score.className = 'score';
        score.textContent = `${data.total.toFixed(1)}/${data.max}`;
        card.appendChild(score);

        const details = document.createElement('div');
        details.style.fontSize = '0.8em';
        details.style.marginTop = '10px';
        details.innerHTML = `
            Azioni: ${data.action_score.toFixed(0)}%<br>
            Timing: ${data.time_score.toFixed(0)}%
        `;
        card.appendChild(details);

        phasesDiv.appendChild(card);
    }

    feedbackContent.appendChild(phasesDiv);

    // Compliance
    const complianceDiv = document.createElement('div');
    complianceDiv.className = 'compliance-badges';

    const complianceLabels = {
        iso27001: 'ISO 27001',
        annex_a16: 'Annex A.16',
        gdpr: 'GDPR'
    };

    for (const [standard, passed] of Object.entries(response.result.compliance)) {
        const badge = document.createElement('div');
        badge.className = `compliance-badge ${passed ? 'pass' : 'fail'}`;
        badge.textContent = `${complianceLabels[standard]}: ${passed ? '✓ Conforme' : '✗ Non conforme'}`;
        complianceDiv.appendChild(badge);
    }

    feedbackContent.appendChild(complianceDiv);

    // Feedback
    if (response.result.feedback) {
        const feedbackDiv = document.createElement('div');
        feedbackDiv.className = 'feedback-text';

        if (response.result.feedback.positive && response.result.feedback.positive.length > 0) {
            const posTitle = document.createElement('h4');
            posTitle.textContent = 'Punti di Forza:';
            posTitle.style.color = '#28a745';
            feedbackDiv.appendChild(posTitle);

            const posList = document.createElement('ul');
            posList.className = 'feedback-list positive';
            response.result.feedback.positive.forEach(item => {
                const li = document.createElement('li');
                li.textContent = item;
                posList.appendChild(li);
            });
            feedbackDiv.appendChild(posList);
        }

        if (response.result.feedback.improvements && response.result.feedback.improvements.length > 0) {
            const impTitle = document.createElement('h4');
            impTitle.textContent = 'Da Migliorare:';
            impTitle.style.color = '#ffc107';
            feedbackDiv.appendChild(impTitle);

            const impList = document.createElement('ul');
            impList.className = 'feedback-list improvements';
            response.result.feedback.improvements.forEach(item => {
                const li = document.createElement('li');
                li.textContent = item;
                impList.appendChild(li);
            });
            feedbackDiv.appendChild(impList);
        }

        if (response.result.feedback.missing_actions && response.result.feedback.missing_actions.length > 0) {
            const missTitle = document.createElement('h4');
            missTitle.textContent = 'Azioni Mancanti:';
            missTitle.style.color = '#dc3545';
            feedbackDiv.appendChild(missTitle);

            const missList = document.createElement('ul');
            missList.className = 'feedback-list missing';
            response.result.feedback.missing_actions.forEach(item => {
                const li = document.createElement('li');
                li.textContent = item;
                missList.appendChild(li);
            });
            feedbackDiv.appendChild(missList);
        }

        feedbackContent.appendChild(feedbackDiv);
    }

    // Show appropriate button
    if (response.is_last) {
        document.getElementById('next-scenario').style.display = 'none';
        document.getElementById('view-report').style.display = 'inline-block';
    } else {
        document.getElementById('next-scenario').style.display = 'inline-block';
        document.getElementById('view-report').style.display = 'none';
    }

    showScreen('feedback-screen');
}

// Next Scenario Button
document.getElementById('next-scenario').addEventListener('click', () => {
    loadScenario();
});

// View Report Button
document.getElementById('view-report').addEventListener('click', () => {
    loadFinalReport();
});

// Load Final Report
async function loadFinalReport() {
    showLoading();

    try {
        const report = await apiCall(`/api/report/${gameState.sessionId}`);

        displayFinalReport(report);
        hideLoading();
    } catch (error) {
        hideLoading();
        alert('Errore nel caricamento del report: ' + error.message);
    }
}

// Display Final Report
function displayFinalReport(report) {
    // Pokemon Badge
    document.getElementById('pokemon-display').textContent = report.pokemon_rank;

    // Summary Stats
    document.getElementById('avg-score').textContent = report.average_score;
    document.getElementById('total-time').textContent = `${report.total_time_minutes} min`;

    // Compliance
    document.getElementById('compliance-iso').textContent = report.compliance.iso27001;
    document.getElementById('compliance-annex').textContent = report.compliance.annex_a16;
    document.getElementById('compliance-gdpr').textContent = report.compliance.gdpr;

    // Scenarios Detail
    const scenariosDetail = document.getElementById('scenarios-detail');
    scenariosDetail.innerHTML = '<h3>Dettaglio Scenari</h3>';

    report.scenarios.forEach(scenario => {
        const card = document.createElement('div');
        card.className = 'scenario-detail-card';

        const title = document.createElement('h4');
        title.textContent = `Scenario ${scenario.number}: ${scenario.type}`;
        card.appendChild(title);

        const score = document.createElement('div');
        score.style.fontSize = '1.5em';
        score.style.fontWeight = 'bold';
        score.style.color = '#667eea';
        score.style.marginBottom = '15px';
        score.textContent = `Punteggio: ${scenario.total_score}`;
        card.appendChild(score);

        if (scenario.scores) {
            const detailGrid = document.createElement('div');
            detailGrid.className = 'detail-grid';

            const phaseNames = {
                recognition: 'Riconoscimento',
                analysis: 'Analisi',
                containment: 'Contenimento',
                mitigation: 'Mitigazione'
            };

            for (const [phase, score] of Object.entries(scenario.scores)) {
                const item = document.createElement('div');
                item.className = 'detail-item';

                const label = document.createElement('span');
                label.className = 'label';
                label.textContent = phaseNames[phase];
                item.appendChild(label);

                const value = document.createElement('span');
                value.className = 'value';
                value.textContent = score.toFixed(1);
                item.appendChild(value);

                detailGrid.appendChild(item);
            }

            card.appendChild(detailGrid);
        }

        // Compliance badges
        const compBadges = document.createElement('div');
        compBadges.style.marginTop = '15px';
        compBadges.style.display = 'flex';
        compBadges.style.gap = '10px';
        compBadges.style.flexWrap = 'wrap';

        const compLabels = {
            iso27001: 'ISO 27001',
            annex_a16: 'Annex A.16',
            gdpr: 'GDPR'
        };

        for (const [standard, passed] of Object.entries(scenario.compliance)) {
            const badge = document.createElement('span');
            badge.className = `compliance-badge ${passed ? 'pass' : 'fail'}`;
            badge.style.fontSize = '0.8em';
            badge.textContent = `${compLabels[standard]}: ${passed ? '✓' : '✗'}`;
            compBadges.appendChild(badge);
        }

        card.appendChild(compBadges);

        scenariosDetail.appendChild(card);
    });

    // Global Feedback
    const globalFeedback = document.getElementById('global-feedback');
    globalFeedback.innerHTML = '';

    if (report.feedback) {
        if (report.feedback.strengths && report.feedback.strengths.length > 0) {
            const section = document.createElement('div');
            section.className = 'feedback-category';

            const title = document.createElement('h4');
            title.textContent = 'Punti di Forza:';
            title.style.color = '#28a745';
            section.appendChild(title);

            const list = document.createElement('ul');
            list.className = 'feedback-list positive';
            report.feedback.strengths.forEach(item => {
                const li = document.createElement('li');
                li.textContent = item;
                list.appendChild(li);
            });
            section.appendChild(list);

            globalFeedback.appendChild(section);
        }

        if (report.feedback.weaknesses && report.feedback.weaknesses.length > 0) {
            const section = document.createElement('div');
            section.className = 'feedback-category';

            const title = document.createElement('h4');
            title.textContent = 'Punti Deboli:';
            title.style.color = '#dc3545';
            section.appendChild(title);

            const list = document.createElement('ul');
            list.className = 'feedback-list missing';
            report.feedback.weaknesses.forEach(item => {
                const li = document.createElement('li');
                li.textContent = item;
                list.appendChild(li);
            });
            section.appendChild(list);

            globalFeedback.appendChild(section);
        }

        if (report.feedback.recommendations && report.feedback.recommendations.length > 0) {
            const section = document.createElement('div');
            section.className = 'feedback-category';

            const title = document.createElement('h4');
            title.textContent = 'Raccomandazioni:';
            title.style.color = '#667eea';
            section.appendChild(title);

            const list = document.createElement('ul');
            list.className = 'feedback-list improvements';
            report.feedback.recommendations.forEach(item => {
                const li = document.createElement('li');
                li.textContent = item;
                list.appendChild(li);
            });
            section.appendChild(list);

            globalFeedback.appendChild(section);
        }
    }

    showScreen('report-screen');
}

// Restart Game Button
document.getElementById('restart-game').addEventListener('click', () => {
    // Reset game state
    gameState = {
        sessionId: null,
        currentScenario: null,
        level: null,
        timerInterval: null,
        startTime: null,
        injectShown: false
    };

    // Reset form
    document.getElementById('start-form').reset();

    // Show welcome screen
    showScreen('welcome-screen');
});
