from flask import Flask, render_template, request, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timedelta
import json
import os
import random

app = Flask(__name__,
            template_folder='app/templates',
            static_folder='app/static')
app.secret_key = os.urandom(24)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///game.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==================== MODELS ====================

class GameSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    player_name = db.Column(db.String(100), nullable=False)
    experience_level = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed = db.Column(db.Boolean, default=False)
    final_score = db.Column(db.Float, default=0.0)
    pokemon_rank = db.Column(db.String(50))

    scenarios = db.relationship('ScenarioResult', backref='session', lazy=True)

class ScenarioResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.Integer, db.ForeignKey('game_session.id'), nullable=False)
    scenario_id = db.Column(db.String(20), nullable=False)
    scenario_number = db.Column(db.Integer, nullable=False)
    scenario_type = db.Column(db.String(50), nullable=False)

    # Scores per fase
    recognition_score = db.Column(db.Float, default=0.0)
    analysis_score = db.Column(db.Float, default=0.0)
    containment_score = db.Column(db.Float, default=0.0)
    mitigation_score = db.Column(db.Float, default=0.0)

    # Tempi (in minuti)
    recognition_time = db.Column(db.Integer, default=0)
    analysis_time = db.Column(db.Integer, default=0)
    containment_time = db.Column(db.Integer, default=0)
    mitigation_time = db.Column(db.Integer, default=0)

    # Conformità
    iso27001_compliant = db.Column(db.Boolean, default=False)
    annex_a16_compliant = db.Column(db.Boolean, default=False)
    gdpr_compliant = db.Column(db.Boolean, default=False)

    # Inject
    inject_handled = db.Column(db.Boolean, default=False)
    inject_score = db.Column(db.Float, default=0.0)

    # Azioni e decisioni
    actions_taken = db.Column(db.Text)  # JSON string
    total_score = db.Column(db.Float, default=0.0)

    completed_at = db.Column(db.DateTime)

# ==================== GAME LOGIC ====================

class GameEngine:
    def __init__(self):
        self.scenarios = self.load_scenarios()

    def load_scenarios(self):
        """Carica gli scenari dal file JSON"""
        with open('app/scenarios/incidents.json', 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_scenarios_for_level(self, level):
        """Ottiene 3 scenari casuali per il livello specificato"""
        level_scenarios = self.scenarios.get(level, [])

        if level == 'pivello':
            # Per pivello, prendiamo tutti e 3 gli scenari in ordine
            return level_scenarios[:3]
        else:
            # Per altri livelli, selezioniamo 3 scenari casuali
            if len(level_scenarios) >= 3:
                return random.sample(level_scenarios, 3)
            else:
                return level_scenarios

    def evaluate_pivello_answer(self, scenario, selected_option):
        """Valuta la risposta per livello Pivello"""
        options = scenario.get('opzioni', [])
        if selected_option < 0 or selected_option >= len(options):
            return {
                'correct': False,
                'explanation': 'Opzione non valida',
                'score': 0
            }

        option = options[selected_option]
        return {
            'correct': option['corretta'],
            'explanation': option['spiegazione'],
            'score': 100 if option['corretta'] else 0
        }

    def evaluate_actions(self, scenario, actions, times):
        """
        Valuta le azioni per scenari Principiante, Intermedio, Esperto

        Args:
            scenario: Lo scenario corrente
            actions: Dict con le azioni per ogni fase {fase: [azioni]}
            times: Dict con i tempi per ogni fase {fase: minuti}

        Returns:
            Dict con scores, conformità, e feedback
        """
        result = {
            'scores': {},
            'compliance': {},
            'feedback': {},
            'total_score': 0
        }

        fasi = scenario.get('fasi', {})
        azioni_corrette = scenario.get('azioni_corrette', [])

        # Valuta ogni fase
        for fase in ['riconoscimento', 'analisi', 'contenimento', 'mitigazione']:
            if fase in fasi:
                fase_info = fasi[fase]
                fase_actions = actions.get(fase, [])
                fase_time = times.get(fase, 0)

                # Calcola score azioni (60% del punteggio)
                action_score = self.score_actions(fase_actions, fase_info['azioni'])

                # Calcola score timing (40% del punteggio)
                time_score = self.score_timing(fase_time, fase_info['tempo_ideale'])

                # Score totale fase
                fase_score = (action_score * 0.6 + time_score * 0.4) * (fase_info['score_max'] / 100)

                result['scores'][fase] = {
                    'action_score': action_score,
                    'time_score': time_score,
                    'total': fase_score,
                    'max': fase_info['score_max']
                }

                result['total_score'] += fase_score

        # Valuta conformità
        conformita = scenario.get('conformita', {})
        result['compliance'] = {
            'iso27001': self.check_iso27001_compliance(actions, scenario),
            'annex_a16': self.check_annex_a16_compliance(actions, scenario),
            'gdpr': self.check_gdpr_compliance(actions, scenario)
        }

        # Genera feedback
        result['feedback'] = self.generate_feedback(actions, azioni_corrette, result['scores'])

        return result

    def score_actions(self, actions_taken, expected_actions):
        """Score le azioni prese rispetto a quelle attese"""
        if not expected_actions:
            return 100

        if not actions_taken:
            return 0

        # Converti in lowercase per confronto
        actions_taken_lower = [a.lower() for a in actions_taken]
        expected_lower = [a.lower() for a in expected_actions]

        # Conta quante azioni attese sono state prese
        matches = 0
        for expected in expected_lower:
            for taken in actions_taken_lower:
                if expected in taken or taken in expected:
                    matches += 1
                    break

        return min(100, (matches / len(expected_actions)) * 100)

    def score_timing(self, actual_time, ideal_time):
        """Score il tempo impiegato rispetto al tempo ideale"""
        if actual_time <= 0:
            return 0

        ratio = actual_time / ideal_time

        if ratio <= 1.0:
            # Perfetto o più veloce
            return 100
        elif ratio <= 1.5:
            # Entro il 50% in più - buono
            return 100 - ((ratio - 1.0) * 40)
        elif ratio <= 2.0:
            # Fino al doppio - accettabile
            return 80 - ((ratio - 1.5) * 40)
        else:
            # Troppo lento
            return max(0, 40 - ((ratio - 2.0) * 20))

    def check_iso27001_compliance(self, actions, scenario):
        """Verifica conformità ISO 27001"""
        # ISO 27001 richiede: identificazione, documentazione, gestione incidenti
        required = ['identificare', 'documentare', 'analisi', 'contenimento']

        all_actions = []
        for fase_actions in actions.values():
            all_actions.extend([a.lower() for a in fase_actions])

        actions_str = ' '.join(all_actions)

        compliance_count = sum(1 for req in required if any(req in action for action in all_actions))

        return compliance_count >= 3  # Almeno 3 su 4

    def check_annex_a16_compliance(self, actions, scenario):
        """Verifica conformità Annex A.16 (gestione incidenti)"""
        # A.16 richiede: responsabilità, procedure, apprendimento
        required_phases = ['riconoscimento', 'contenimento', 'mitigazione']

        # Verifica che almeno queste fasi abbiano azioni
        compliance = sum(1 for phase in required_phases if phase in actions and len(actions[phase]) > 0)

        return compliance >= 2

    def check_gdpr_compliance(self, actions, scenario):
        """Verifica conformità GDPR"""
        conformita = scenario.get('conformita', {})

        # Se lo scenario non richiede GDPR, è compliant
        if not conformita.get('gdpr'):
            return True

        all_actions = []
        for fase_actions in actions.values():
            all_actions.extend([a.lower() for a in fase_actions])

        actions_str = ' '.join(all_actions)

        # GDPR richiede: valutazione data breach, notifica tempestiva, documentazione
        gdpr_keywords = ['gdpr', 'notifica', 'data breach', 'dpo', 'privacy', '72 ore', 'interessati']

        gdpr_mentions = sum(1 for keyword in gdpr_keywords if keyword in actions_str)

        return gdpr_mentions >= 2

    def generate_feedback(self, actions, expected_actions, scores):
        """Genera feedback dettagliato"""
        feedback = {
            'positive': [],
            'improvements': [],
            'missing_actions': []
        }

        # Feedback positivo per punteggi alti
        for fase, score_info in scores.items():
            if score_info['total'] >= score_info['max'] * 0.8:
                feedback['positive'].append(f"Ottima gestione della fase di {fase}")
            elif score_info['total'] >= score_info['max'] * 0.6:
                feedback['improvements'].append(f"Fase di {fase} gestita adeguatamente ma migliorabile")
            else:
                feedback['improvements'].append(f"La fase di {fase} necessita miglioramenti significativi")

        # Identifica azioni mancanti
        all_taken = []
        for fase_actions in actions.values():
            all_taken.extend([a.lower() for a in fase_actions])

        for expected in expected_actions:
            found = False
            for taken in all_taken:
                if expected.lower() in taken or taken in expected.lower():
                    found = True
                    break

            if not found:
                feedback['missing_actions'].append(expected)

        return feedback

    def get_pokemon_rank(self, total_score, level):
        """
        Assegna un grado Pokemon basato sul punteggio

        Ranges:
        - 90-100: Leggendari
        - 75-89: Evoluzioni finali forti
        - 60-74: Evoluzioni intermedie
        - 40-59: Forme base
        - 0-39: Uova/Deboli
        """
        if total_score >= 90:
            ranks = {
                'pivello': 'Pikachu - Promettente!',
                'principiante': 'Charizard - Forte!',
                'intermedio': 'Dragonite - Potente!',
                'esperto': 'Mewtwo - Leggendario!'
            }
        elif total_score >= 75:
            ranks = {
                'pivello': 'Eevee - Versatile!',
                'principiante': 'Arcanine - Fedele!',
                'intermedio': 'Gyarados - Temibile!',
                'esperto': 'Articuno - Mitico!'
            }
        elif total_score >= 60:
            ranks = {
                'pivello': 'Squirtle - Promettente!',
                'principiante': 'Wartortle - In crescita!',
                'intermedio': 'Machoke - Determinato!',
                'esperto': 'Alakazam - Intelligente!'
            }
        elif total_score >= 40:
            ranks = {
                'pivello': 'Caterpie - Agli inizi!',
                'principiante': 'Pidgey - Comune!',
                'intermedio': 'Rattata - Da allenare!',
                'esperto': 'Magikarp - Pazienza!'
            }
        else:
            ranks = {
                'pivello': 'Uovo - Continua ad allenarti!',
                'principiante': 'Uovo - Serve più esperienza!',
                'intermedio': 'Magikarp - Molto da imparare!',
                'esperto': 'Magikarp - Rivedere le basi!'
            }

        return ranks.get(level, 'Sconosciuto')

# Inizializza game engine
game_engine = GameEngine()

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Pagina iniziale"""
    return render_template('index.html')

@app.route('/api/start', methods=['POST'])
def start_game():
    """Inizia una nuova sessione di gioco"""
    data = request.json
    player_name = data.get('player_name')
    experience_level = data.get('experience_level')

    if not player_name or not experience_level:
        return jsonify({'error': 'Nome e livello esperienza richiesti'}), 400

    # Crea nuova sessione
    session_obj = GameSession(
        player_name=player_name,
        experience_level=experience_level
    )
    db.session.add(session_obj)
    db.session.commit()

    # Salva in session
    session['game_session_id'] = session_obj.id
    session['current_scenario'] = 0
    session['start_time'] = datetime.utcnow().isoformat()

    # Ottieni scenari
    scenarios = game_engine.get_scenarios_for_level(experience_level)
    session['scenarios'] = [s['id'] for s in scenarios]

    return jsonify({
        'session_id': session_obj.id,
        'message': f'Benvenuto {player_name}! Prepárati per la prima sfida.',
        'level': experience_level,
        'total_scenarios': len(scenarios)
    })

@app.route('/api/scenario/current', methods=['GET'])
def get_current_scenario():
    """Ottiene lo scenario corrente"""
    if 'game_session_id' not in session:
        return jsonify({'error': 'Nessuna sessione attiva'}), 400

    game_session = GameSession.query.get(session['game_session_id'])
    scenario_index = session.get('current_scenario', 0)
    scenario_ids = session.get('scenarios', [])

    if scenario_index >= len(scenario_ids):
        return jsonify({'completed': True, 'message': 'Hai completato tutti gli scenari!'})

    scenario_id = scenario_ids[scenario_index]

    # Trova lo scenario
    level = game_session.experience_level
    scenarios = game_engine.scenarios[level]
    scenario = next((s for s in scenarios if s['id'] == scenario_id), None)

    if not scenario:
        return jsonify({'error': 'Scenario non trovato'}), 404

    # Prepara dati scenario (senza rivelare soluzioni)
    scenario_data = {
        'id': scenario['id'],
        'number': scenario_index + 1,
        'total': len(scenario_ids),
        'tipo': scenario['tipo'],
        'descrizione': scenario['descrizione'],
        'level': level
    }

    # Per pivello, includi le opzioni
    if level == 'pivello':
        scenario_data['opzioni'] = [
            {'index': i, 'testo': opt['testo']}
            for i, opt in enumerate(scenario.get('opzioni', []))
        ]
    else:
        # Per altri livelli, includi indizi
        scenario_data['indizi'] = scenario.get('indizi', [])

    # Salva timestamp inizio scenario
    session['scenario_start_time'] = datetime.utcnow().isoformat()

    return jsonify(scenario_data)

@app.route('/api/scenario/submit', methods=['POST'])
def submit_scenario():
    """Sottomette la soluzione per lo scenario corrente"""
    if 'game_session_id' not in session:
        return jsonify({'error': 'Nessuna sessione attiva'}), 400

    data = request.json
    game_session = GameSession.query.get(session['game_session_id'])
    scenario_index = session.get('current_scenario', 0)
    scenario_ids = session.get('scenarios', [])
    scenario_id = scenario_ids[scenario_index]

    # Trova lo scenario
    level = game_session.experience_level
    scenarios = game_engine.scenarios[level]
    scenario = next((s for s in scenarios if s['id'] == scenario_id), None)

    if not scenario:
        return jsonify({'error': 'Scenario non trovato'}), 404

    # Valuta la risposta
    result = None

    if level == 'pivello':
        # Valuta risposta multipla
        selected_option = data.get('selected_option')
        result = game_engine.evaluate_pivello_answer(scenario, selected_option)

        # Salva risultato
        scenario_result = ScenarioResult(
            session_id=game_session.id,
            scenario_id=scenario_id,
            scenario_number=scenario_index + 1,
            scenario_type=scenario['tipo'],
            total_score=result['score'],
            completed_at=datetime.utcnow()
        )
        db.session.add(scenario_result)

    else:
        # Valuta azioni e tempi
        actions = data.get('actions', {})
        times = data.get('times', {})

        result = game_engine.evaluate_actions(scenario, actions, times)

        # Salva risultato
        scenario_result = ScenarioResult(
            session_id=game_session.id,
            scenario_id=scenario_id,
            scenario_number=scenario_index + 1,
            scenario_type=scenario['tipo'],
            recognition_score=result['scores'].get('riconoscimento', {}).get('total', 0),
            analysis_score=result['scores'].get('analisi', {}).get('total', 0),
            containment_score=result['scores'].get('contenimento', {}).get('total', 0),
            mitigation_score=result['scores'].get('mitigazione', {}).get('total', 0),
            recognition_time=times.get('riconoscimento', 0),
            analysis_time=times.get('analisi', 0),
            containment_time=times.get('contenimento', 0),
            mitigation_time=times.get('mitigazione', 0),
            iso27001_compliant=result['compliance'].get('iso27001', False),
            annex_a16_compliant=result['compliance'].get('annex_a16', False),
            gdpr_compliant=result['compliance'].get('gdpr', False),
            actions_taken=json.dumps(actions),
            total_score=result['total_score'],
            completed_at=datetime.utcnow()
        )
        db.session.add(scenario_result)

    db.session.commit()

    # Avanza allo scenario successivo
    session['current_scenario'] = scenario_index + 1

    # Verifica se è l'ultimo scenario
    is_last = (scenario_index + 1) >= len(scenario_ids)

    response = {
        'result': result,
        'is_last': is_last
    }

    # Se è l'ultimo, calcola il report finale
    if is_last:
        final_report = calculate_final_report(game_session.id)
        response['final_report'] = final_report

    return jsonify(response)

@app.route('/api/inject', methods=['GET'])
def get_inject():
    """Ottiene l'inject per lo scenario corrente (se applicabile)"""
    if 'game_session_id' not in session:
        return jsonify({'error': 'Nessuna sessione attiva'}), 400

    game_session = GameSession.query.get(session['game_session_id'])
    level = game_session.experience_level

    # Solo per Intermedio ed Esperto
    if level not in ['intermedio', 'esperto']:
        return jsonify({'inject': None})

    scenario_index = session.get('current_scenario', 0)
    scenario_ids = session.get('scenarios', [])
    scenario_id = scenario_ids[scenario_index]

    # Trova lo scenario
    scenarios = game_engine.scenarios[level]
    scenario = next((s for s in scenarios if s['id'] == scenario_id), None)

    if not scenario or 'inject' not in scenario or scenario['inject'] is None:
        return jsonify({'inject': None})

    inject = scenario['inject']

    # Verifica il timing (quando mostrare l'inject)
    # Per semplicità, mostriamo dopo che è passato un po' di tempo
    # In una versione più avanzata, potremmo mostrarlo in un momento specifico

    return jsonify({
        'inject': {
            'descrizione': inject['descrizione'],
            'timing': inject['timing']
        }
    })

@app.route('/api/inject/submit', methods=['POST'])
def submit_inject():
    """Sottomette la risposta all'inject"""
    if 'game_session_id' not in session:
        return jsonify({'error': 'Nessuna sessione attiva'}), 400

    data = request.json
    response_text = data.get('response', '')

    game_session = GameSession.query.get(session['game_session_id'])
    scenario_index = session.get('current_scenario', 0)
    scenario_ids = session.get('scenarios', [])
    scenario_id = scenario_ids[scenario_index]

    # Trova lo scenario
    level = game_session.experience_level
    scenarios = game_engine.scenarios[level]
    scenario = next((s for s in scenarios if s['id'] == scenario_id), None)

    if not scenario or 'inject' not in scenario:
        return jsonify({'error': 'Nessun inject per questo scenario'}), 400

    inject = scenario['inject']

    # Valuta la risposta (semplificato - basato su keyword)
    score = 0
    feedback = ''

    response_lower = response_text.lower()
    correct_keywords = inject['risposta_corretta'].lower().split()

    keyword_matches = sum(1 for keyword in correct_keywords if keyword in response_lower)

    if keyword_matches >= len(correct_keywords) * 0.6:
        score = inject['score']
        feedback = 'Ottima gestione dell\'inject!'
    elif keyword_matches >= len(correct_keywords) * 0.3:
        score = inject['score'] * 0.6
        feedback = 'Risposta parzialmente corretta all\'inject.'
    else:
        score = 0
        feedback = 'La gestione dell\'inject può essere migliorata.'

    # Aggiorna il risultato dello scenario corrente
    scenario_result = ScenarioResult.query.filter_by(
        session_id=game_session.id,
        scenario_id=scenario_id
    ).first()

    if scenario_result:
        scenario_result.inject_handled = True
        scenario_result.inject_score = score
        scenario_result.total_score += score
        db.session.commit()

    return jsonify({
        'score': score,
        'feedback': feedback,
        'risposta_corretta': inject['risposta_corretta']
    })

@app.route('/api/report/<int:session_id>', methods=['GET'])
def get_report(session_id):
    """Ottiene il report finale della sessione"""
    report = calculate_final_report(session_id)
    return jsonify(report)

def calculate_final_report(session_id):
    """Calcola il report finale della sessione"""
    game_session = GameSession.query.get(session_id)
    if not game_session:
        return {'error': 'Sessione non trovata'}

    scenarios = ScenarioResult.query.filter_by(session_id=session_id).all()

    if not scenarios:
        return {'error': 'Nessuno scenario completato'}

    # Calcola statistiche
    total_score = sum(s.total_score for s in scenarios)
    avg_score = total_score / len(scenarios)

    # Conformità
    iso_compliant = sum(1 for s in scenarios if s.iso27001_compliant)
    annex_compliant = sum(1 for s in scenarios if s.annex_a16_compliant)
    gdpr_compliant = sum(1 for s in scenarios if s.gdpr_compliant)

    # Tempi
    total_time = sum(
        s.recognition_time + s.analysis_time + s.containment_time + s.mitigation_time
        for s in scenarios
    )

    # Pokemon rank
    pokemon_rank = game_engine.get_pokemon_rank(avg_score, game_session.experience_level)

    # Aggiorna sessione
    game_session.completed = True
    game_session.final_score = avg_score
    game_session.pokemon_rank = pokemon_rank
    db.session.commit()

    # Prepara report
    report = {
        'player_name': game_session.player_name,
        'experience_level': game_session.experience_level,
        'total_scenarios': len(scenarios),
        'average_score': round(avg_score, 2),
        'total_score': round(total_score, 2),
        'pokemon_rank': pokemon_rank,
        'compliance': {
            'iso27001': f"{iso_compliant}/{len(scenarios)}",
            'annex_a16': f"{annex_compliant}/{len(scenarios)}",
            'gdpr': f"{gdpr_compliant}/{len(scenarios)}"
        },
        'total_time_minutes': total_time,
        'scenarios': []
    }

    for s in scenarios:
        scenario_info = {
            'number': s.scenario_number,
            'type': s.scenario_type,
            'total_score': round(s.total_score, 2),
            'scores': {
                'recognition': round(s.recognition_score, 2),
                'analysis': round(s.analysis_score, 2),
                'containment': round(s.containment_score, 2),
                'mitigation': round(s.mitigation_score, 2)
            },
            'times': {
                'recognition': s.recognition_time,
                'analysis': s.analysis_time,
                'containment': s.containment_time,
                'mitigation': s.mitigation_time
            },
            'compliance': {
                'iso27001': s.iso27001_compliant,
                'annex_a16': s.annex_a16_compliant,
                'gdpr': s.gdpr_compliant
            }
        }

        if s.inject_handled:
            scenario_info['inject_score'] = round(s.inject_score, 2)

        report['scenarios'].append(scenario_info)

    # Genera feedback globale
    report['feedback'] = generate_global_feedback(report)

    return report

def generate_global_feedback(report):
    """Genera feedback globale sulla performance"""
    feedback = {
        'strengths': [],
        'weaknesses': [],
        'recommendations': []
    }

    avg_score = report['average_score']

    # Analizza punti di forza
    if avg_score >= 80:
        feedback['strengths'].append('Eccellente capacità complessiva di gestione incidenti')

    # Analizza fasi
    all_phases_scores = {
        'recognition': [],
        'analysis': [],
        'containment': [],
        'mitigation': []
    }

    for scenario in report['scenarios']:
        for phase, score in scenario['scores'].items():
            all_phases_scores[phase].append(score)

    for phase, scores in all_phases_scores.items():
        if scores:  # Solo se ci sono punteggi
            avg_phase = sum(scores) / len(scores)
            phase_name = {
                'recognition': 'Riconoscimento',
                'analysis': 'Analisi',
                'containment': 'Contenimento',
                'mitigation': 'Mitigazione'
            }[phase]

            if avg_phase >= 20:  # Più dell'80% del max (25)
                feedback['strengths'].append(f'Ottima fase di {phase_name}')
            elif avg_phase < 15:  # Meno del 60%
                feedback['weaknesses'].append(f'Migliorare la fase di {phase_name}')

    # Analizza conformità
    compliance = report['compliance']
    for standard, value in compliance.items():
        passed, total = map(int, value.split('/'))
        if passed < total:
            standard_name = {
                'iso27001': 'ISO 27001',
                'annex_a16': 'Annex A.16',
                'gdpr': 'GDPR'
            }[standard]
            feedback['recommendations'].append(f'Approfondire i requisiti {standard_name}')

    # Raccomandazioni generali
    if avg_score < 60:
        feedback['recommendations'].append('Consigliata formazione approfondita sulla gestione incidenti')
    if avg_score < 80:
        feedback['recommendations'].append('Esercitarsi con più scenari per migliorare la tempestività')

    return feedback

# ==================== INITIALIZE DB ====================

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
