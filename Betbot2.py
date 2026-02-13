# betting_bot_funcional.py
# VERSIÓN CORREGIDA - CON FALLBACKS Y DIAGNÓSTICO

import logging
import requests
import smtplib
import ssl
import sys
import traceback
from datetime import datetime
from typing import Dict, List, Optional
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import math
import statistics

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

TELEGRAM_TOKEN = "7661394085:AAEmW-M_TYl4kMEM_TQhx5T1fl_9nB8qK84"
API_FOOTBALL_KEY = "18e980817ace467499f0f2bf80ecf004"

EMAIL_CONFIG = {
    'sender': 'Deliveredjtxx@hotmail.com',
    'password': 'fdbvkzjflmumatdn',
    'receiver': 'Deliveredjtxx@hotmail.com',
    'smtp_server': 'smtp-mail.outlook.com',
    'smtp_port': 587
}

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============================================================================
# DATOS MOCK (Respaldo si API falla)
# ============================================================================

MOCK_DATA = {
    58: [  # Aston Villa
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': False, 'result': 'W', 'team_goals': 3, 'opp_goals': 1},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'W', 'team_goals': 3, 'opp_goals': 0},
    ],
    397: [  # Brighton
        {'home': False, 'result': 'L', 'team_goals': 1, 'opp_goals': 2},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
        {'home': True, 'result': 'D', 'team_goals': 0, 'opp_goals': 0},
        {'home': False, 'result': 'L', 'team_goals': 1, 'opp_goals': 3},
    ],
    65: [  # Man City
        {'home': True, 'result': 'W', 'team_goals': 3, 'opp_goals': 1},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
        {'home': True, 'result': 'W', 'team_goals': 4, 'opp_goals': 0},
        {'home': False, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
    ],
    63: [  # Fulham
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 1, 'opp_goals': 3},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
    ],
    351: [  # Nottingham Forest
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': True, 'result': 'D', 'team_goals': 0, 'opp_goals': 0},
    ],
    76: [  # Wolves
        {'home': False, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': True, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 3},
    ],
    354: [  # Crystal Palace
        {'home': True, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': False, 'result': 'W', 'team_goals': 3, 'opp_goals': 1},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
    ],
    328: [  # Burnley
        {'home': False, 'result': 'L', 'team_goals': 1, 'opp_goals': 3},
        {'home': True, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': False, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': True, 'result': 'L', 'team_goals': 0, 'opp_goals': 3},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
    ],
    67: [  # Newcastle
        {'home': True, 'result': 'W', 'team_goals': 3, 'opp_goals': 0},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
    ],
    62: [  # Everton
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 1, 'opp_goals': 3},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': False, 'result': 'D', 'team_goals': 0, 'opp_goals': 0},
    ],
    86: [  # Real Madrid
        {'home': True, 'result': 'W', 'team_goals': 3, 'opp_goals': 1},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': False, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': True, 'result': 'W', 'team_goals': 4, 'opp_goals': 0},
    ],
    95: [  # Valencia
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 1, 'opp_goals': 3},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
        {'home': False, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
    ],
    81: [  # Barcelona
        {'home': True, 'result': 'W', 'team_goals': 3, 'opp_goals': 0},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'W', 'team_goals': 3, 'opp_goals': 1},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
    ],
    78: [  # Atletico Madrid
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
        {'home': True, 'result': 'W', 'team_goals': 1, 'opp_goals': 0},
        {'home': False, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': True, 'result': 'W', 'team_goals': 3, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 1},
    ],
    77: [  # Athletic Bilbao
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'W', 'team_goals': 3, 'opp_goals': 1},
        {'home': False, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
    ],
    90: [  # Real Betis
        {'home': False, 'result': 'L', 'team_goals': 1, 'opp_goals': 3},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': True, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': False, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
    ],
    92: [  # Real Sociedad
        {'home': True, 'result': 'D', 'team_goals': 0, 'opp_goals': 0},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'W', 'team_goals': 3, 'opp_goals': 0},
    ],
    559: [  # Sevilla
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 1, 'opp_goals': 3},
        {'home': True, 'result': 'D', 'team_goals': 0, 'opp_goals': 0},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
    ],
    79: [  # Osasuna
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'W', 'team_goals': 2, 'opp_goals': 1},
        {'home': True, 'result': 'W', 'team_goals': 1, 'opp_goals': 0},
    ],
    87: [  # Rayo Vallecano
        {'home': False, 'result': 'L', 'team_goals': 0, 'opp_goals': 2},
        {'home': True, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
        {'home': False, 'result': 'L', 'team_goals': 1, 'opp_goals': 3},
        {'home': True, 'result': 'W', 'team_goals': 2, 'opp_goals': 0},
        {'home': False, 'result': 'D', 'team_goals': 1, 'opp_goals': 1},
    ],
}

# ============================================================================
# ANALIZADOR
# ============================================================================

class StatisticalAnalyzer:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.football-data.org/v4"
        self.headers = {'X-Auth-Token': api_key}
        self.api_working = False
    
    def test_connection(self) -> bool:
        """Prueba si la API funciona"""
        try:
            url = f"{self.base_url}/competitions/2021/teams"
            response = requests.get(url, headers=self.headers, timeout=10)
            self.api_working = (response.status_code == 200)
            return self.api_working
        except:
            self.api_working = False
            return False
    
    def get_team_matches(self, team_id: int, limit: int = 10) -> List[Dict]:
        """Obtiene partidos de API o usa mock si falla"""
        if not self.api_working:
            return MOCK_DATA.get(team_id, MOCK_DATA[58])
        
        url = f"{self.base_url}/teams/{team_id}/matches"
        params = {'limit': limit, 'status': 'FINISHED'}
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                return self._format_matches(data.get('matches', []), team_id)
            else:
                return MOCK_DATA.get(team_id, MOCK_DATA[58])
        except:
            return MOCK_DATA.get(team_id, MOCK_DATA[58])
    
    def _format_matches(self, matches: List[Dict], team_id: int) -> List[Dict]:
        formatted = []
        for match in matches:
            home_id = match['homeTeam']['id']
            is_home = (team_id == home_id)
            home_goals = match['score']['fullTime'].get('home', 0) or 0
            away_goals = match['score']['fullTime'].get('away', 0) or 0
            
            if is_home:
                result = 'W' if home_goals > away_goals else ('D' if home_goals == away_goals else 'L')
                team_goals, opp_goals = home_goals, away_goals
            else:
                result = 'W' if away_goals > home_goals else ('D' if away_goals == home_goals else 'L')
                team_goals, opp_goals = away_goals, home_goals
            
            formatted.append({
                'home': is_home, 'result': result,
                'team_goals': team_goals, 'opp_goals': opp_goals
            })
        return formatted
    
    def calculate_stats(self, matches: List[Dict]) -> Dict:
        if not matches:
            return {'form': 50, 'avg_scored': 0, 'avg_conceded': 0, 'home_advantage': 1.0}
        
        weights = [0.20, 0.18, 0.16, 0.14, 0.12, 0.09, 0.06, 0.03, 0.01, 0.01]
        form_score = 0
        for i, match in enumerate(matches[:10]):
            w = weights[i] if i < len(weights) else 0.01
            points = 3 if match['result'] == 'W' else (1 if match['result'] == 'D' else 0)
            form_score += points * w
        
        form_score = (form_score / 3) * 100
        
        scored = [m['team_goals'] for m in matches]
        conceded = [m['opp_goals'] for m in matches]
        
        home_matches = [m for m in matches if m['home']]
        away_matches = [m for m in matches if not m['home']]
        home_points = sum(3 if m['result'] == 'W' else (1 if m['result'] == 'D' else 0) for m in home_matches)
        away_points = sum(3 if m['result'] == 'W' else (1 if m['result'] == 'D' else 0) for m in away_matches)
        home_ppg = home_points / len(home_matches) if home_matches else 1.5
        away_ppg = away_points / len(away_matches) if away_matches else 1.0
        home_adv = home_ppg / away_ppg if away_ppg > 0 else 1.3
        
        return {
            'form': round(form_score, 2),
            'avg_scored': round(statistics.mean(scored), 2) if scored else 0,
            'avg_conceded': round(statistics.mean(conceded), 2) if conceded else 0,
            'home_advantage': round(home_adv, 2)
        }
    
    def poisson_prob(self, lambda_h: float, lambda_a: float) -> Dict:
        ph, pd, pa = 0, 0, 0
        for h in range(5):
            for a in range(5):
                p = (math.exp(-lambda_h) * (lambda_h ** h) / math.factorial(h)) * \
                    (math.exp(-lambda_a) * (lambda_a ** a) / math.factorial(a))
                if h > a: ph += p
                elif h == a: pd += p
                else: pa += p
        total = ph + pd + pa
        return {'1': round(ph/total*100, 1), 'X': round(pd/total*100, 1), '2': round(pa/total*100, 1)}
    
    def predict(self, home_id: int, away_id: int, home_name: str, away_name: str, league: str) -> Optional[Dict]:
        home_matches = self.get_team_matches(home_id, 10)
        away_matches = self.get_team_matches(away_id, 10)
        
        if len(home_matches) < 3 or len(away_matches) < 3:
            return None
        
        hs = self.calculate_stats(home_matches)
        aws = self.calculate_stats(away_matches)
        
        home_attack = (hs['form'] * 0.3 + hs['avg_scored'] * 20) * hs['home_advantage']
        home_defense = 100 - (hs['avg_conceded'] * 15)
        away_attack = aws['form'] * 0.3 + aws['avg_scored'] * 20
        away_defense = 100 - (aws['avg_conceded'] * 15)
        
        expected_h = max(0.5, (home_attack + (100 - away_defense)) / 40)
        expected_a = max(0.5, (away_attack + (100 - home_defense)) / 45)
        
        probs = self.poisson_prob(expected_h, expected_a)
        max_prob = max(probs.values())
        best = max(probs, key=probs.get)
        
        if max_prob < 52:
            return None
        
        outcomes = {'1': '1 (Victoria Local)', 'X': 'X (Empate)', '2': '2 (Victoria Visitante)'}
        
        if max_prob >= 70:
            stake, level = "3 unidades 🔥🔥🔥", 3
        elif max_prob >= 60:
            stake, level = "2 unidades 🔥🔥", 2
        else:
            stake, level = "1 unidad 🔥", 1
        
        total_goals = expected_h + expected_a
        
        return {
            'league': league,
            'match': f"{home_name} vs {away_name}",
            'prediction': outcomes[best],
            'bet_code': best,
            'confidence': max_prob,
            'stake': stake,
            'stake_level': level,
            'probabilities': probs,
            'expected_goals': {'home': round(expected_h, 2), 'away': round(expected_a, 2)},
            'over_under': "Over 2.5" if total_goals > 2.5 else "Under 2.5",
            'btts': "Sí" if (expected_h > 1.2 and expected_a > 1.0) else "No",
            'asian': f"{home_name} -0.5 AH" if probs['1'] > 58 else (f"{away_name} -0.5 AH" if probs['2'] > 58 else f"{home_name} +0.0 AH"),
            'stats': f"Forma: {hs['form']:.0f}-{aws['form']:.0f} | Goles: {hs['avg_scored']:.1f}-{aws['avg_scored']:.1f}",
            'data_source': 'API' if self.api_working else 'Mock'
        }

# ============================================================================
# EMAIL (CON MANEJO DE ERRORES)
# ============================================================================

class EmailService:
    def __init__(self, config: Dict):
        self.config = config
        self.working = False
        self.error_msg = ""
        self.test_connection()
    
    def test_connection(self):
        """Prueba email al inicio"""
        try:
            context = ssl.create_default_context()
            with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port'], timeout=10) as server:
                server.starttls(context=context)
                server.login(self.config['sender'], self.config['password'])
                self.working = True
        except smtplib.SMTPAuthenticationError:
            self.error_msg = "Contraseña incorrecta"
        except Exception as e:
            self.error_msg = str(e)
    
    def send(self, predictions: List[Dict], subject: str) -> bool:
        if not self.working:
            return False
        
        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = subject
            msg['From'] = self.config['sender']
            msg['To'] = self.config['receiver']
            
            html = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; background: #f4f4f4; }}
                    .container {{ max-width: 600px; margin: 0 auto; background: white; padding: 20px; }}
                    .header {{ background: #2c3e50; color: white; padding: 20px; text-align: center; }}
                    .pick {{ border-left: 4px solid #3498db; padding: 15px; margin: 10px 0; background: #f9f9f9; }}
                    .high {{ border-left-color: #e74c3c; }}
                    .med {{ border-left-color: #f39c12; }}
                    .low {{ border-left-color: #95a5a6; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🎯 PREDICCIONES - {datetime.now().strftime('%d/%m/%Y')}</h1>
                        <p>Análisis de 10 partidos</p>
                    </div>
            """
            
            for p in predictions:
                css = 'high' if p['confidence'] >= 70 else ('med' if p['confidence'] >= 60 else 'low')
                html += f"""
                    <div class="pick {css}">
                        <h3>{p['match']} ({p['league']})</h3>
                        <p><strong>{p['prediction']}</strong> - Confianza: {p['confidence']}%</p>
                        <p>Stake: {p['stake']}</p>
                        <p>Prob: 1({p['probabilities']['1']}%) X({p['probabilities']['X']}%) 2({p['probabilities']['2']}%)</p>
                        <p>{p['over_under']} | BTTS: {p['btts']} | {p['asian']}</p>
                        <p style="font-size: 11px; color: #666;">{p['stats']}</p>
                    </div>
                """
            
            html += """
                    <div style="text-align: center; color: #7f8c8d; font-size: 12px; margin-top: 20px;">
                        <p>Bot de Apuestas - Método 1 Estadístico</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            msg.attach(MIMEText(html, 'html'))
            
            context = ssl.create_default_context()
            with smtplib.SMTP(self.config['smtp_server'], self.config['smtp_port'], timeout=10) as server:
                server.starttls(context=context)
                server.login(self.config['sender'], self.config['password'])
                server.sendmail(self.config['sender'], self.config