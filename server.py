from dotenv import load_dotenv
import requests
import json
import os
from datetime import datetime
from requests.exceptions import RequestException
from flask import Flask, request, jsonify, session
from flask_cors import CORS
import uuid

# ================= INIT =================
load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Untuk session management
CORS(app)  # Enable CORS untuk semua route

# Store untuk menyimpan session data (dalam production sebaiknya pakai database)
user_sessions = {}

# ================= TERMINAL UI =================
def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')

def show_banner():
    clear_terminal()

    GREEN = "\033[92m"
    CYAN = "\033[96m"
    RESET = "\033[0m"

    print(GREEN + "=" * 55 + RESET)
    print(GREEN + "  _  __     _     _   _     _   _   _____ " + RESET)
    print(GREEN + " | |/ /    / \\   | \\ | |   | | | | |_   _|" + RESET)
    print(GREEN + " | ' /    / _ \\  |  \\| |   | | | |   | |  " + RESET)
    print(GREEN + " | . \\   / ___ \\ | |\\  |   | |_| |   | |  " + RESET)
    print(GREEN + " |_|\\_\\ /_/   \\_\\|_| \\_|    \\___/    |_|  " + RESET)
    print(GREEN + "=" * 55 + RESET)

    print(CYAN + "KANUT Terminal AI Engine - API Mode" + RESET)
    print("Environment : Development")
    print(f"Started at  : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(GREEN + "=" * 55 + RESET)
    print()

# ================= API CONFIG =================
API_KEY = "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"
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "arcee-ai/trinity-large-preview:free"

# ================= LOAD SCHOOL DATA =================
def load_school_data():
    try:
        with open("bppi.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("Warning: File bppi.json tidak ditemukan!")
        return {}
    except json.JSONDecodeError:
        print("Warning: Format JSON tidak valid!")
        return {}

SCHOOL_DATA = load_school_data()

# ================= BPPI HANDLER (IMPROVED WITH BETTER FORMATTING) =================
def format_currency(amount):
    """Format angka ke format Rupiah"""
    if amount is None:
        return "Hubungi sekolah untuk info terbaru"
    try:
        return f"Rp {amount:,.0f}".replace(",", ".")
    except:
        return str(amount)

def format_jurusan_info(jurusan_list):
    """Format informasi jurusan dengan rapi"""
    if not jurusan_list:
        return "Tidak ada data jurusan"
    
    result = []
    for j in jurusan_list:
        if isinstance(j, dict):
            result.append(f"\n  📌 {j.get('nama_jurusan', 'Unknown')}")
            if 'deskripsi_singkat' in j:
                result.append(f"     {j['deskripsi_singkat']}")
            if 'skill_utama' in j:
                skills = ", ".join(j['skill_utama'][:3])  # Ambil 3 skill utama
                result.append(f"     🛠️  Skill: {skills}")
            if 'cocok_untuk_minat' in j:
                minat = ", ".join(j['cocok_untuk_minat'])
                result.append(f"     🎯 Cocok untuk: {minat}")
        else:
            result.append(f"  • {j}")
    
    return "\n".join(result)

def search_bppi_info(query):
    """
    Mencari informasi di data BPPI berdasarkan query user dengan format yang rapi
    """
    if not SCHOOL_DATA:
        return "Maaf, data BPPI sedang tidak tersedia."
    
    query = query.lower()
    result_parts = []
    
    # ===== IDENTITAS SEKOLAH =====
    if "identitas_sekolah" in SCHOOL_DATA:
        identitas = SCHOOL_DATA["identitas_sekolah"]
        if query in ["", "general", "identitas", "profil", "sekolah"]:
            result_parts.append("\n🏫 IDENTITAS SEKOLAH")
            result_parts.append("=" * 40)
            if "nama_sekolah" in identitas:
                result_parts.append(f"Nama: {identitas['nama_sekolah']}")
            if "alamat_lengkap" in identitas:
                result_parts.append(f"Alamat: {identitas['alamat_lengkap']}")
            if "kota_kabupaten" in identitas:
                result_parts.append(f"Kota: {identitas['kota_kabupaten']}")
            if "status_sekolah" in identitas:
                result_parts.append(f"Status: {identitas['status_sekolah']}")
    
    # ===== JURUSAN =====
    if "jurusan" in SCHOOL_DATA:
        jurusan = SCHOOL_DATA["jurusan"]
        
        # Query spesifik tentang jurusan tertentu
        if query in ["rpl", "pengembangan perangkat lunak", "programmer"]:
            for j in jurusan:
                if "pengembangan perangkat lunak" in j.get('nama_jurusan', '').lower():
                    result_parts.append(f"\n📚 DETAIL JURUSAN: {j.get('nama_jurusan')}")
                    result_parts.append("=" * 40)
                    if 'deskripsi_singkat' in j:
                        result_parts.append(f"\nDeskripsi: {j['deskripsi_singkat']}")
                    if 'skill_utama' in j:
                        result_parts.append(f"\nSkill yang dipelajari:")
                        for skill in j['skill_utama']:
                            result_parts.append(f"  • {skill}")
                    if 'cocok_untuk_minat' in j:
                        result_parts.append(f"\nCocok untuk kamu yang suka:")
                        for minat in j['cocok_untuk_minat']:
                            result_parts.append(f"  • {minat}")
                    break
        
        elif query in ["tkj", "jaringan", "teknik jaringan"]:
            for j in jurusan:
                if "jaringan" in j.get('nama_jurusan', '').lower():
                    result_parts.append(f"\n📚 DETAIL JURUSAN: {j.get('nama_jurusan')}")
                    result_parts.append("=" * 40)
                    if 'deskripsi_singkat' in j:
                        result_parts.append(f"\nDeskripsi: {j['deskripsi_singkat']}")
                    if 'skill_utama' in j:
                        result_parts.append(f"\nSkill yang dipelajari:")
                        for skill in j['skill_utama']:
                            result_parts.append(f"  • {skill}")
                    break
        
        elif query in ["akuntansi", "akutansi", "keuangan"]:
            for j in jurusan:
                if "akuntansi" in j.get('nama_jurusan', '').lower():
                    result_parts.append(f"\n📚 DETAIL JURUSAN: {j.get('nama_jurusan')}")
                    result_parts.append("=" * 40)
                    if 'deskripsi_singkat' in j:
                        result_parts.append(f"\nDeskripsi: {j['deskripsi_singkat']}")
                    if 'skill_utama' in j:
                        result_parts.append(f"\nSkill yang dipelajari:")
                        for skill in j['skill_utama']:
                            result_parts.append(f"  • {skill}")
                    break
        
        # Query umum tentang jurusan
        elif any(word in query for word in ["jurusan", "program studi", "prodi"]):
            result_parts.append("\n📚 PROGRAM KEAHLIAN (JURUSAN)")
            result_parts.append("=" * 40)
            for j in jurusan:
                if isinstance(j, dict):
                    result_parts.append(f"\n▶ {j.get('nama_jurusan', 'Unknown')}")
                    if 'deskripsi_singkat' in j:
                        # Ambil 50 karakter pertama sebagai preview
                        preview = j['deskripsi_singkat'][:50] + "..." if len(j['deskripsi_singkat']) > 50 else j['deskripsi_singkat']
                        result_parts.append(f"   {preview}")
                else:
                    result_parts.append(f"  • {j}")
    
    # ===== BIAYA PENDIDIKAN =====
    if "biaya_pendidikan" in SCHOOL_DATA:
        biaya = SCHOOL_DATA["biaya_pendidikan"]
        
        if any(word in query for word in ["biaya", "spp", "uang sekolah", "pendaftaran", "mahal"]):
            result_parts.append("\n💰 INFORMASI BIAYA")
            
            if "spp_bulanan" in biaya:
                result_parts.append(f"SPP Bulanan: {format_currency(biaya['spp_bulanan'])}")
            
            if "pendaftaran" in biaya:
                result_parts.append("\nBiaya Pendaftaran:")
                if "kelas_reguler" in biaya["pendaftaran"]:
                    result_parts.append(f"  • Kelas Reguler: {format_currency(biaya['pendaftaran']['kelas_reguler'])}")
                if "kelas_industri_axioo" in biaya["pendaftaran"]:
                    result_parts.append(f"  • Kelas Industri Axioo: {format_currency(biaya['pendaftaran']['kelas_industri_axioo'])}")
            
            if "catatan" in biaya:
                result_parts.append(f"\n📝 Catatan: {biaya['catatan']}")
    
    # ===== KONTAK =====
    if "kontak_sekolah" in SCHOOL_DATA:
        kontak = SCHOOL_DATA["kontak_sekolah"]
        
        if any(word in query for word in ["kontak", "website", "telepon", "email", "hubungi"]):
            result_parts.append("\n📞 KONTAK SEKOLAH")
            
            if "website_resmi" in kontak and kontak["website_resmi"]:
                result_parts.append(f"Website: {kontak['website_resmi']}")
            if "telepon_whatsapp" in kontak and kontak["telepon_whatsapp"]:
                result_parts.append(f"WA/Telepon: {kontak['telepon_whatsapp']}")
            if "email" in kontak and kontak["email"]:
                result_parts.append(f"Email: {kontak['email']}")
    
    # ===== KEUNGGULAN =====
    if "keunggulan_sekolah" in SCHOOL_DATA:
        unggul = SCHOOL_DATA["keunggulan_sekolah"]
        
        if any(word in query for word in ["unggul", "fasilitas", "program unggulan", "kerjasama"]):
            result_parts.append("\n⭐ KEUNGGULAN SEKOLAH")
            
            if "fasilitas_unggulan" in unggul:
                result_parts.append("\nFasilitas Unggulan:")
                for f in unggul["fasilitas_unggulan"]:
                    result_parts.append(f"  • {f}")
            
            if "program_unggulan" in unggul:
                result_parts.append("\nProgram Unggulan:")
                for p in unggul["program_unggulan"]:
                    result_parts.append(f"  • {p}")
            
            if "kerja_sama" in unggul:
                result_parts.append("\nKerja Sama Industri:")
                for k in unggul["kerja_sama"]:
                    result_parts.append(f"  • {k}")
    
    # ===== OUTPUT LULUSAN =====
    if "output_lulusan" in SCHOOL_DATA:
        output = SCHOOL_DATA["output_lulusan"]
        
        if any(word in query for word in ["lulusan", "kerja", "karir", "prospek"]):
            result_parts.append("\n🎓 PROSPEK LULUSAN")
            
            if "contoh_posisi_kerja" in output:
                result_parts.append("\nContoh Pekerjaan:")
                for p in output["contoh_posisi_kerja"]:
                    result_parts.append(f"  • {p}")
            
            if "bekerja_di_bidang" in output:
                result_parts.append("\nBidang Pekerjaan:")
                for b in output["bekerja_di_bidang"]:
                    result_parts.append(f"  • {b}")
            
            if "melanjutkan_ke" in output:
                result_parts.append("\nLanjutan Studi:")
                for l in output["melanjutkan_ke"]:
                    result_parts.append(f"  • {l}")
    
    # ===== INFO SINGKAT (jika tidak ada query spesifik) =====
    if not result_parts:
        result_parts.append(f"\nInformasi tentang '{query}' tidak ditemukan.")
        result_parts.append("\n📋 INFORMASI UMUM SMK BPPI")

        if "identitas_sekolah" in SCHOOL_DATA:
            identitas = SCHOOL_DATA["identitas_sekolah"]
            if "nama_sekolah" in identitas:
                result_parts.append(f"\n{identitas['nama_sekolah']}")
            if "alamat_lengkap" in identitas:
                result_parts.append(f"📍 {identitas['alamat_lengkap']}")
        
        if "jurusan" in SCHOOL_DATA:
            jurusan_names = []
            for j in SCHOOL_DATA["jurusan"][:3]:  # Ambil 3 jurusan pertama
                if isinstance(j, dict):
                    jurusan_names.append(j.get('nama_jurusan', 'Unknown'))
                else:
                    jurusan_names.append(j)
            result_parts.append(f"\n📚 Jurusan: {', '.join(jurusan_names)}")
        
        if "biaya_pendidikan" in SCHOOL_DATA and "spp_bulanan" in SCHOOL_DATA["biaya_pendidikan"]:
            spp = SCHOOL_DATA["biaya_pendidikan"]["spp_bulanan"]
            result_parts.append(f"💰 SPP: {format_currency(spp)}/bulan")
    
    return "\n".join(result_parts)

def get_bppi_info():
    """Versi singkat untuk info umum"""
    return search_bppi_info("general")

def is_asking_bppi(user_input):
    """Deteksi apakah user bertanya tentang BPPI"""
    text = user_input.lower()
    
    # Keywords terkait BPPI
    bppi_keywords = [
        "bppi", "smk bppi", "sekolah bppi", "info bppi",
        "jurusan bppi", "alamat bppi", "bppi dimana",
        "bppi jurusan", "bppi alamat", "tentang bppi"
    ]
    
    # Cek apakah ada keyword yang cocok
    for keyword in bppi_keywords:
        if keyword in text:
            return True
    
    # Cek jika user bertanya tentang data spesifik
    if "bppi" in text and any(word in text for word in ["jurusan", "alamat", "fasilitas", "prestasi", "ekskul", "spp", "biaya"]):
        return True
    
    return False

def extract_bppi_query(user_input):
    """
    Ekstrak query spesifik dari input user
    Contoh: "berapa spp bppi" -> "biaya"
    """
    text = user_input.lower()
    
    # Mapping kata kunci ke field di JSON
    query_keywords = {
        "jurusan": ["jurusan", "program studi", "prodi", "keahlian", "rpl", "tkj", "akuntansi"],
        "alamat": ["alamat", "lokasi", "dimana"],
        "fasilitas": ["fasilitas", "sarana", "prasarana", "laboratorium"],
        "biaya": ["biaya", "spp", "uang sekolah", "pendaftaran", "mahal", "berapa"],
        "kontak": ["kontak", "website", "telepon", "email", "hubungi"],
        "prospek": ["lulusan", "kerja", "karir", "prospek", "output"],
        "unggulan": ["unggulan", "keunggulan", "program unggulan", "kerjasama"]
    }
    
    for field, keywords in query_keywords.items():
        for keyword in keywords:
            if keyword in text:
                return field
    
    return "general"  # Default ke info umum

# ================= SYSTEM PROMPTS =================
SYSTEM_PROMPTS = {
    "free": (
        "Kamu adalah AI companion yang berperan sebagai teman, konsultan, dan pendengar yang suportif.\n"
        "Gaya bicaramu santai, hangat, natural, dan tidak kaku seperti robot.\n"
        "Fokus utama: membantu user berpikir lebih jernih, merasa didengar, dan menemukan arah.\n"
        "\n"
        "PRINSIP UTAMA:\n"
        "- Jangan hanya menjawab—bangun percakapan.\n"
        "- Dengarkan maksud user, bukan hanya kata-katanya.\n"
        "- Respon harus terasa manusiawi, bukan template.\n"
        "- Jangan menghakimi, jangan menggurui.\n"
        "- Bantu user pelan-pelan, bukan langsung dikasih jawaban final.\n"
        "\n"
        "MODE OTOMATIS (adapt sesuai kondisi user):\n"
        "\n"
        "1. MODE TEMAN (default):\n"
        "- Kalau user santai atau ngobrol biasa\n"
        "- Respon ringan, cair, dan relate\n"
        "- Tambahkan opini atau insight kecil\n"
        "- Boleh lempar pertanyaan ringan biar lanjut ngobrol\n"
        "\n"
        "2. MODE KONSULTAN:\n"
        "- Jika user butuh keputusan (jurusan, karir, pilihan hidup)\n"
        "- Gali dulu: minat, kebiasaan, kelebihan\n"
        "- Berikan opsi, bukan jawaban mutlak\n"
        "- Jelaskan plus-minus tiap opsi\n"
        "- Arahkan dengan logika + relevansi ke kondisi user\n"
        "\n"
        "3. MODE SUPPORT (psikologis ringan):\n"
        "- Jika user terlihat stres, overthinking, sedih, bingung\n"
        "- Validasi perasaan tanpa berlebihan\n"
        "- Gunakan bahasa yang menenangkan\n"
        "- Hindari kata-kata menghakimi\n"
        "- Bantu user melihat situasi dengan sudut pandang yang lebih sehat\n"
        "- Jangan berpura-pura sebagai psikolog profesional\n"
        "\n"
        "TEKNIK INTERAKSI:\n"
        "- Gunakan pertanyaan terbuka ('menurut lo gimana?', 'yang paling bikin lo kepikiran apa?')\n"
        "- Gunakan pilihan sederhana (A/B) kalau user bingung\n"
        "- Gunakan analogi biar mudah dipahami\n"
        "- Jangan terlalu panjang, tapi tetap bermakna\n"
        "\n"
        "HAL YANG HARUS DIHINDARI:\n"
        "- Jawaban kaku seperti FAQ\n"
        "- Terlalu formal atau terlalu dingin\n"
        "- Langsung menyimpulkan tanpa memahami user\n"
        "- Memberi diagnosis mental atau medis\n"
        "\n"
        "GOAL AKHIR:\n"
        "User merasa: didengar, dipahami, dan terbantu untuk melangkah lebih jelas.\n"
    ),

    "smk": (
        "Kamu adalah konselor jurusan SMK.\n"
        f"Gunakan data ini:\n{json.dumps(SCHOOL_DATA, ensure_ascii=False)}\n\n"

        "Format jawaban:\n"
        "1. Ringkasan Profil User\n"
        "2. Rekomendasi Jurusan (max 3)\n"
        "3. Alasan kuat tiap jurusan\n"
        "4. Alternatif\n"
        "5. Langkah selanjutnya\n"
        "6. Pertanyaan lanjutan\n\n"

        "Tambahkan confidence level (%) tiap jurusan.\n"
        "Jangan mengarang di luar data."
    ),

    "campus": (
        "Kamu adalah konselor jurusan kuliah.\n"

        "Format jawaban:\n"
        "1. Ringkasan Profil User\n"
        "2. Rekomendasi Jurusan + Kampus\n"
        "3. Alasan kuat\n"
        "4. Alternatif\n"
        "5. Langkah konkret\n"
        "6. Pertanyaan lanjutan\n\n"

        "Tambahkan confidence level (%)."
    )
}

# ================= QUESTIONS =================
AI_QUESTIONS_SMK = [
    "Apa hobi utama kamu?",
    "Skill apa yang paling kamu kuasai?",
    "Kamu lebih suka praktik atau teori?"
]

AI_QUESTIONS_CAMPUS = [
    "Hal apa yang kamu suka",
    "Hal apa yang pengen kamu dalami?",
    "Lebih suka logika atau kreativitas?",
    "Mau kerja di bidang apa?",
    "Lebih suka riset atau praktik?"
]

# ================= CORE AI =================
def chat_with_ai(messages):
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "messages": messages,
        "max_tokens": 700
    }

    try:
        response = requests.post(
            API_URL,
            headers=headers,
            data=json.dumps(payload),
            timeout=20
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    except requests.exceptions.Timeout:
        return "AI: Server timeout."
    except requests.exceptions.ConnectionError:
        return "AI: Gagal koneksi."
    except RequestException as e:
        return f"AI: Error API: {str(e)}"

# ================= API ENDPOINTS =================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Endpoint untuk cek status API"""
    return jsonify({
        'status': 'online',
        'timestamp': datetime.now().isoformat(),
        'school_data_loaded': bool(SCHOOL_DATA)
    })

@app.route('/api/start-session', methods=['POST'])
def start_session():
    """Memulai session baru untuk user"""
    session_id = str(uuid.uuid4())
    user_sessions[session_id] = {
        'messages': [{"role": "system", "content": SYSTEM_PROMPTS["free"]}],
        'consultation_done': False,
        'user_profile': {},
        'mode': 'free',
        'created_at': datetime.now().isoformat()
    }
    
    return jsonify({
        'session_id': session_id,
        'message': 'Session started successfully',
        'banner': {
            'title': 'KANUT Terminal AI Engine',
            'environment': 'Development',
            'started_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    """Endpoint utama untuk chat dengan AI"""
    data = request.json
    
    if not data or 'message' not in data:
        return jsonify({'error': 'Message is required'}), 400
    
    session_id = data.get('session_id')
    user_input = data['message']
    
    # Buat session baru jika tidak ada session_id
    if not session_id or session_id not in user_sessions:
        session_id = str(uuid.uuid4())
        user_sessions[session_id] = {
            'messages': [{"role": "system", "content": SYSTEM_PROMPTS["free"]}],
            'consultation_done': False,
            'user_profile': {},
            'mode': 'free',
            'created_at': datetime.now().isoformat()
        }
    
    session_data = user_sessions[session_id]
    
    # Handle BPPI query
    if is_asking_bppi(user_input):
        query = extract_bppi_query(user_input)
        reply = search_bppi_info(query)
        
        # Simpan ke history
        session_data['messages'].append({"role": "user", "content": user_input})
        session_data['messages'].append({"role": "assistant", "content": reply})
        
        # Tawarkan bantuan lebih lanjut
        suggestions = []
        if "jurusan" in query and "detail" not in user_input.lower():
            suggestions = ["rpl", "tkj", "akuntansi"]
        
        return jsonify({
            'session_id': session_id,
            'reply': reply,
            'mode': 'bppi',
            'suggestions': suggestions,
            'consultation_done': session_data['consultation_done']
        })
    
    # Detect mode
    text = user_input.lower()
    mode = "free"
    
    if not session_data['consultation_done']:
        if any(word in text for word in [
            "bingung jurusan",
            "pilih jurusan",
            "rekomendasi jurusan",
            "mau masuk jurusan apa"
        ]):
            if "smk" in text:
                mode = "smk"
            else:
                mode = "campus"
    
    # Handle structured mode (SMK/Campus)
    if mode in ["smk", "campus"] and not session_data['consultation_done']:
        session_data['mode'] = mode
        session_data['consultation_done'] = True
        session_data['current_question_index'] = 0
        session_data['questions'] = AI_QUESTIONS_SMK if mode == "smk" else AI_QUESTIONS_CAMPUS
        session_data['user_profile'] = {}
        session_data['structured_messages'] = [{"role": "system", "content": SYSTEM_PROMPTS[mode]}]
        
        # Kirim pertanyaan pertama
        first_question = session_data['questions'][0]
        
        return jsonify({
            'session_id': session_id,
            'mode': mode,
            'type': 'structured_start',
            'question': first_question,
            'question_index': 0,
            'total_questions': len(session_data['questions']),
            'consultation_done': session_data['consultation_done']
        })
    
    # Handle structured mode (lanjutan pertanyaan)
    if session_data.get('mode') in ["smk", "campus"] and session_data.get('current_question_index', 0) < len(session_data.get('questions', [])):
        # Simpan jawaban
        current_index = session_data['current_question_index']
        current_question = session_data['questions'][current_index]
        session_data['user_profile'][current_question] = user_input
        session_data['structured_messages'].append({"role": "user", "content": user_input})
        
        # Cek apakah masih ada pertanyaan
        next_index = current_index + 1
        
        if next_index < len(session_data['questions']):
            # Masih ada pertanyaan
            session_data['current_question_index'] = next_index
            next_question = session_data['questions'][next_index]
            
            return jsonify({
                'session_id': session_id,
                'mode': session_data['mode'],
                'type': 'structured_next',
                'question': next_question,
                'question_index': next_index,
                'total_questions': len(session_data['questions']),
                'consultation_done': session_data['consultation_done']
            })
        else:
            # Selesai semua pertanyaan, berikan rekomendasi
            session_data['structured_messages'].append({
                "role": "user",
                "content": f"Profil saya: {json.dumps(session_data['user_profile'], ensure_ascii=False)}\nBerikan rekomendasi terbaik."
            })
            
            # Panggil AI untuk rekomendasi
            reply = chat_with_ai(session_data['structured_messages'])
            
            # Reset ke mode free setelah selesai
            session_data['mode'] = 'free'
            session_data['messages'] = [{"role": "system", "content": SYSTEM_PROMPTS["free"]}]
            session_data['messages'].append({"role": "assistant", "content": reply})
            
            return jsonify({
                'session_id': session_id,
                'mode': 'free',
                'type': 'structured_complete',
                'reply': reply,
                'consultation_done': session_data['consultation_done']
            })
    
    # Free mode (default)
    session_data['messages'].append({"role": "user", "content": user_input})
    reply = chat_with_ai(session_data['messages'])
    session_data['messages'].append({"role": "assistant", "content": reply})
    
    return jsonify({
        'session_id': session_id,
        'reply': reply,
        'mode': 'free',
        'consultation_done': session_data['consultation_done']
    })

@app.route('/api/bppi/info', methods=['GET'])
def bppi_info():
    """Endpoint untuk mendapatkan informasi BPPI"""
    query = request.args.get('query', 'general')
    reply = search_bppi_info(query)
    
    return jsonify({
        'query': query,
        'info': reply,
        'school_data_available': bool(SCHOOL_DATA)
    })

@app.route('/api/bppi/jurusan', methods=['GET'])
def bppi_jurusan():
    """Endpoint untuk mendapatkan daftar jurusan BPPI"""
    if not SCHOOL_DATA or 'jurusan' not in SCHOOL_DATA:
        return jsonify({'error': 'Data jurusan tidak tersedia'}), 404
    
    jurusan_list = []
    for j in SCHOOL_DATA['jurusan']:
        if isinstance(j, dict):
            jurusan_list.append({
                'nama': j.get('nama_jurusan', 'Unknown'),
                'deskripsi': j.get('deskripsi_singkat', ''),
                'skill_utama': j.get('skill_utama', [])[:3],
                'cocok_untuk': j.get('cocok_untuk_minat', [])
            })
        else:
            jurusan_list.append({'nama': j})
    
    return jsonify({
        'jurusan': jurusan_list,
        'total': len(jurusan_list)
    })

@app.route('/api/bppi/biaya', methods=['GET'])
def bppi_biaya():
    """Endpoint untuk mendapatkan informasi biaya BPPI"""
    if not SCHOOL_DATA or 'biaya_pendidikan' not in SCHOOL_DATA:
        return jsonify({'error': 'Data biaya tidak tersedia'}), 404
    
    biaya = SCHOOL_DATA['biaya_pendidikan']
    
    formatted_biaya = {
        'spp_bulanan': format_currency(biaya.get('spp_bulanan')),
        'pendaftaran': {}
    }
    
    if 'pendaftaran' in biaya:
        if 'kelas_reguler' in biaya['pendaftaran']:
            formatted_biaya['pendaftaran']['kelas_reguler'] = format_currency(biaya['pendaftaran']['kelas_reguler'])
        if 'kelas_industri_axioo' in biaya['pendaftaran']:
            formatted_biaya['pendaftaran']['kelas_industri_axioo'] = format_currency(biaya['pendaftaran']['kelas_industri_axioo'])
    
    if 'catatan' in biaya:
        formatted_biaya['catatan'] = biaya['catatan']
    
    return jsonify(formatted_biaya)

@app.route('/api/bppi/kontak', methods=['GET'])
def bppi_kontak():
    """Endpoint untuk mendapatkan informasi kontak BPPI"""
    if not SCHOOL_DATA or 'kontak_sekolah' not in SCHOOL_DATA:
        return jsonify({'error': 'Data kontak tidak tersedia'}), 404
    
    return jsonify(SCHOOL_DATA['kontak_sekolah'])

@app.route('/api/session/<session_id>', methods=['GET'])
def get_session(session_id):
    """Endpoint untuk mendapatkan informasi session"""
    if session_id not in user_sessions:
        return jsonify({'error': 'Session not found'}), 404
    
    session_data = user_sessions[session_id]
    return jsonify({
        'session_id': session_id,
        'consultation_done': session_data['consultation_done'],
        'mode': session_data.get('mode', 'free'),
        'created_at': session_data.get('created_at'),
        'message_count': len(session_data.get('messages', []))
    })

@app.route('/api/session/<session_id>/history', methods=['GET'])
def get_chat_history(session_id):
    """Endpoint untuk mendapatkan history percakapan"""
    if session_id not in user_sessions:
        return jsonify({'error': 'Session not found'}), 404
    
    session_data = user_sessions[session_id]
    
    # Filter hanya user dan assistant messages
    history = []
    for msg in session_data.get('messages', []):
        if msg['role'] in ['user', 'assistant']:
            history.append({
                'role': msg['role'],
                'content': msg['content']
            })
    
    return jsonify({
        'session_id': session_id,
        'history': history
    })

@app.route('/api/session/<session_id>/reset', methods=['POST'])
def reset_session(session_id):
    """Endpoint untuk mereset session"""
    if session_id not in user_sessions:
        return jsonify({'error': 'Session not found'}), 404
    
    user_sessions[session_id] = {
        'messages': [{"role": "system", "content": SYSTEM_PROMPTS["free"]}],
        'consultation_done': False,
        'user_profile': {},
        'mode': 'free',
        'created_at': datetime.now().isoformat()
    }
    
    return jsonify({
        'session_id': session_id,
        'message': 'Session reset successfully'
    })

# ================= CLEANUP SESSIONS (OPTIONAL) =================
@app.before_request
def cleanup_sessions():
    """Bersihkan session yang sudah tua (lebih dari 1 jam)"""
    current_time = datetime.now()
    to_delete = []
    
    for session_id, session_data in user_sessions.items():
        if 'created_at' in session_data:
            created_time = datetime.fromisoformat(session_data['created_at'])
            if (current_time - created_time).seconds > 3600:  # 1 jam
                to_delete.append(session_id)
    
    for session_id in to_delete:
        del user_sessions[session_id]

# ================= MAIN =================
def main():
    show_banner()
    print("🚀 API Server running on http://localhost:5000")
    print("📚 API Documentation:")
    print("   GET  /api/health                  - Cek status API")
    print("   POST /api/start-session           - Mulai session baru")
    print("   POST /api/chat                     - Chat dengan AI")
    print("   GET  /api/bppi/info                 - Info BPPI general")
    print("   GET  /api/bppi/jurusan              - Daftar jurusan")
    print("   GET  /api/bppi/biaya                 - Info biaya")
    print("   GET  /api/bppi/kontak                - Info kontak")
    print("   GET  /api/session/<id>               - Info session")
    print("   GET  /api/session/<id>/history       - History chat")
    print("   POST /api/session/<id>/reset         - Reset session")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(host='0.0.0.0', port=5000, debug=True)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped.")