import os
import random
from cs50 import SQL
from flask import Flask, render_template, request, jsonify
from flask_session import Session

app = Flask(__name__)

# Configure session
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure database
db = SQL("sqlite:///typing.db")

# Create tables if they don't exist
db.execute("""
    CREATE TABLE IF NOT EXISTS scores (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        wpm INTEGER NOT NULL,
        accuracy REAL NOT NULL,
        mode TEXT NOT NULL,
        difficulty TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    )
""")

# Word lists by language and difficulty
WORDS = {
    "english": {
        "easy": [
            "the", "be", "to", "of", "and", "a", "in", "that", "have", "it",
            "for", "not", "on", "with", "he", "as", "you", "do", "at", "this",
            "but", "his", "by", "from", "they", "we", "say", "her", "she", "or",
            "an", "will", "my", "one", "all", "would", "there", "their", "what",
            "so", "up", "out", "if", "about", "who", "get", "which", "go", "me",
            "when", "make", "can", "like", "time", "no", "just", "him", "know",
            "take", "people", "into", "year", "your", "good", "some", "could",
            "them", "see", "other", "than", "then", "now", "look", "only", "come",
            "its", "over", "think", "also", "back", "after", "use", "two", "how",
            "our", "work", "first", "well", "way", "even", "new", "want", "because"
        ],
        "medium": [
            "people", "time", "year", "way", "day", "think", "know", "take",
            "see", "come", "could", "now", "than", "like", "other", "how",
            "then", "its", "our", "two", "more", "these", "want", "look",
            "also", "through", "after", "work", "first", "well", "even",
            "new", "because", "any", "give", "most", "world", "between",
            "need", "large", "often", "hand", "high", "place", "hold",
            "before", "small", "number", "always", "during", "without", "again",
            "around", "change", "better", "under", "might", "great", "where",
            "help", "through", "much", "before", "right", "too", "same", "those"
        ],
        "hard": [
            "outlaw", "frontier", "wilderness", "redemption", "consequence",
            "philosophy", "circumstance", "extraordinary", "acknowledge",
            "government", "independence", "administration", "environment",
            "sophisticated", "determination", "accomplishment", "revolutionary",
            "approximately", "characteristics", "communication", "significant",
            "psychological", "responsibilities", "understanding", "opportunities",
            "development", "establishment", "organization", "implementation",
            "consideration", "investigation", "participation", "collaboration",
            "improvement", "achievement", "performance", "requirement", "solution"
        ]
    },
    "turkish": {
        "easy": [
            "ve", "bir", "bu", "ben", "sen", "biz", "siz", "ev", "su", "gün",
            "yol", "el", "göz", "çok", "az", "var", "yok", "ile", "için", "son",
            "ilk", "iyi", "kötü", "gel", "git", "bak", "al", "ver", "oku", "yaz",
            "kalem", "kağıt", "masa", "sandalye", "kapı", "pencere", "duvar",
            "zemin", "tavan", "bahçe", "çiçek", "ağaç", "kuş", "kedi", "köpek",
            "anne", "baba", "kardeş", "arkadaş", "komşu", "öğretmen", "doktor",
            "mühendis", "pilot", "şoför", "aşçı", "baker", "sanatçı", "müzisyen"
        ],
        "medium": [
            "insan", "zaman", "şehir", "kitap", "çalışma", "arkadaş", "okul",
            "bilgi", "dünya", "hayat", "güzel", "başarı", "düşünce", "öğrenci",
            "öğretmen", "bilgisayar", "program", "deneme", "klavye", "hızlı",
            "yavaş", "kolay", "zor", "kısa", "uzun", "geniş", "dar", "yüksek",
            "alçak", "ağır", "hafif", "sıcak", "soğuk", "kuru", "yağmurlu",
            "güneşli", "bulutlu", "rüzgarlı", "karlı", "sisli", "stormlu",
            "memnun", "mutlu", "üzgün", "kızgın", "şaşkın", "endişeli", "rahat"
        ],
        "hard": [
            "sorumluluk", "iletişim", "geliştirme", "değerlendirme", "araştırma",
            "özgürlük", "kararlılık", "tecrübe", "yönetim", "teknoloji",
            "uygulama", "çözümleme", "yaratıcılık", "alışkanlık", "organizasyon",
            "katılımcılık", "işbirliği", "dayanışma", "sürdürülebilirlik", "yenilikçilik",
            "verimlilik", "kalite", "standart", "performans", "hedef", "strateji",
            "planlama", "uygulama", "denetim", "iyileştirme", "gelişme", "başarı",
            "liderlik", "yöneticilik", "girişimcilik", "risk", "fırsat", "çözüm"
        ]
    },
    "spanish": {
        "easy": [
            "el", "la", "de", "que", "y", "a", "en", "un", "ser", "se",
            "no", "haber", "por", "con", "su", "para", "como", "estar", "tener", "le",
            "lo", "todo", "pero", "más", "hacer", "o", "poder", "decir", "este",
            "ir", "otro", "ese", "si", "me", "ya", "ver", "porque", "sí", "uno",
            "muy", "dar", "cuando", "mucho", "quien", "donde", "desde", "hasta",
            "tanto", "ese", "aquel", "los", "las", "unos", "unas", "mi", "tu",
            "nuestro", "vuestra", "este", "esta", "estos", "estas", "ese", "esa"
        ],
        "medium": [
            "persona", "tiempo", "mundo", "trabajo", "vida", "casa", "forma",
            "parte", "lugar", "momento", "palabra", "camino", "amigo", "escuela",
            "ciudad", "familia", "historia", "mañana", "noche", "clase",
            "problema", "ejemplo", "grupo", "cambio", "resultado", "punto",
            "tipo", "número", "cosa", "hombre", "mujer", "niño", "niña",
            "padre", "madre", "hermano", "hermana", "abuelo", "abuela",
            "cabeza", "mano", "pie", "ojo", "boca", "corazón", "alma"
        ],
        "hard": [
            "responsabilidad", "comunicación", "conocimiento", "desarrollo",
            "pensamiento", "extraordinario", "administración", "oportunidad",
            "característica", "independencia", "determinación", "aprendizaje",
            "participación", "colaboración", "sostenibilidad", "innovación",
            "productividad", "calidad", "estándar", "rendimiento", "objetivo",
            "estrategia", "planificación", "implementación", "evaluación",
            "mejora", "desarrollo", "éxito", "liderazgo", "gestión", "emprendimiento"
        ]
    }
}


def generate_text(mode, difficulty, language):
    language_words = WORDS.get(language, WORDS["english"])
    words = language_words.get(difficulty, language_words["medium"])

    if mode == "words":
        shuffled_words = words.copy()
        random.shuffle(shuffled_words)
        if len(shuffled_words) >= 50:
            return " ".join(shuffled_words[:50])
        else:
            return " ".join((shuffled_words * (50 // len(shuffled_words) + 1))[:50])
    elif mode == "timed":
        shuffled_words = words.copy()
        random.shuffle(shuffled_words)
        if len(shuffled_words) >= 100:
            return " ".join(shuffled_words[:100])
        else:
            return " ".join((shuffled_words * (100 // len(shuffled_words) + 1))[:100])
    else:  # normal
        shuffled_words = words.copy()
        random.shuffle(shuffled_words)
        if len(shuffled_words) >= 30:
            return " ".join(shuffled_words[:30])
        else:
            return " ".join((shuffled_words * (30 // len(shuffled_words) + 1))[:30])


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/test")
def test():
    mode = request.args.get("mode", "normal")
    difficulty = request.args.get("difficulty", "medium")
    theme = request.args.get("theme", "dark")
    language = request.args.get("language", "english")
    text = generate_text(mode, difficulty, language)
    return render_template("test.html", text=text, mode=mode, difficulty=difficulty, theme=theme, language=language)


@app.route("/save_score", methods=["POST"])
def save_score():
    data = request.get_json()
    name = data.get("name", "Anonymous")
    wpm = data.get("wpm", 0)
    accuracy = data.get("accuracy", 0)
    mode = data.get("mode", "normal")
    difficulty = data.get("difficulty", "medium")

    db.execute(
        "INSERT INTO scores (name, wpm, accuracy, mode, difficulty) VALUES (?, ?, ?, ?, ?)",
        name, wpm, accuracy, mode, difficulty
    )

    return jsonify({"success": True})


@app.route("/result")
def result():
    wpm = request.args.get("wpm", 0)
    accuracy = request.args.get("accuracy", 0)
    mode = request.args.get("mode", "normal")
    difficulty = request.args.get("difficulty", "medium")
    name = request.args.get("name", "Anonymous")

    # Personal best
    personal_best = db.execute(
        "SELECT MAX(wpm) as best FROM scores WHERE name = ?", name
    )
    best_wpm = personal_best[0]["best"] if personal_best[0]["best"] else wpm

    # Global rank
    rank = db.execute(
        "SELECT COUNT(*) as rank FROM scores WHERE wpm > ?", int(wpm)
    )
    global_rank = rank[0]["rank"] + 1

    return render_template("result.html",
        wpm=wpm,
        accuracy=accuracy,
        mode=mode,
        difficulty=difficulty,
        name=name,
        best_wpm=best_wpm,
        global_rank=global_rank
    )


@app.route("/leaderboard")
def leaderboard():
    mode = request.args.get("mode", "all")

    if mode == "all":
        scores = db.execute(
            "SELECT name, wpm, accuracy, mode, difficulty, timestamp FROM scores ORDER BY wpm DESC LIMIT 20"
        )
    else:
        scores = db.execute(
            "SELECT name, wpm, accuracy, mode, difficulty, timestamp FROM scores WHERE mode = ? ORDER BY wpm DESC LIMIT 20",
            mode
        )

    return render_template("leaderboard.html", scores=scores, selected_mode=mode)


if __name__ == "__main__":
    app.run(debug=True)
