# 🗳️ Feedback Board — Ürün Geri Bildirim & Oylama Panosu

<div align="center">

**Kullanıcılarınızın sesini duyun.** Geri bildirimleri toplayın, oylayın ve Kanban tarzı bir panoyla takip edin.

**Durum:** Çalışan MVP + deployment/CI altyapısı. Auth, admin status yönetimi, migration, Docker ve CI dahildir.

[![Python](https://img.shields.io/badge/Python-3.11+-3776ab?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-d71f00?logo=sqlalchemy&logoColor=white)](https://sqlalchemy.org)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.4+-06b6d4?logo=tailwindcss&logoColor=white)](https://tailwindcss.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

</div>

---

## 📋 İçindekiler

- [🎯 Özellikler](#-özellikler)
- [🛠️ Teknoloji Yığını](#️-teknoloji-yığını)
- [📂 Klasör Yapısı](#-klasör-yapısı)
- [🚀 Hızlı Başlangıç](#-hızlı-başlangıç)
- [⚙️ Ortam Değişkenleri](#️-ortam-değişkenleri)
- [📡 API Dokümantasyonu](#-api-dokümantasyonu)
- [🗄️ Veritabanı Şeması](#️-veritabanı-şeması)
- [🔒 Güvenlik](#-güvenlik)
- [🤝 Katkıda Bulunma](#-katkıda-bulunma)
- [📄 Lisans](#-lisans)

---

## 🎯 Özellikler

| Özellik | Açıklama |
|---------|----------|
| 📝 **Geri Bildirim Yönetimi** | Yeni öneriler oluşturun, düzenleyin ve silin |
| 🗳️ **Oylama Sistemi** | Toggle-vote ile tek tıkla oy verin/geri çekin |
| 🚫 **Mükerrer Oy Engeli** | DB seviyesinde `UniqueConstraint` + uygulama katmanı kontrolü |
| 📊 **Akıllı Sıralama** | En çok oy alan, en yeni, trend — istediğiniz gibi sıralayın |
| 📋 **Kanban Panosu** | 5 kolon: Açık → İnceleme → Planlandı → Geliştirme → Tamamlandı |
| 🔍 **Arama & Filtreleme** | Başlık, açıklama, durum ve kategori bazlı filtreleme |
| 🔐 **JWT Kimlik Doğrulama** | Güvenli Bearer token tabanlı auth |
| 🛡️ **Admin Yönetimi** | Admin kullanıcı feedback durumunu güncelleyebilir |
| ✏️ **Detay Aksiyonları** | Düzenleme, silme ve oy verenleri görüntüleme |
| 🚀 **Migration & Deploy** | Alembic, Docker Compose, GitHub Actions CI |
| 🎨 **Modern UI** | Tailwind CSS ile responsive, şık Kanban arayüzü |
| 📖 **Swagger/ReDoc** | Otomatik oluşturulan interaktif API dokümantasyonu |
| 🏷️ **Kategoriler** | Özellik, Hata, İyileştirme, Diğer kategorileri |

---

## 🛠️ Teknoloji Yığını

### Backend
| Kütüphane | Versiyon | Kullanım |
|-----------|----------|----------|
| **FastAPI** | ≥0.115 | Async web framework, otomatik API docs |
| **SQLAlchemy** | ≥2.0 | ORM — deklaratif modeller, ilişkiler |
| **Pydantic** | ≥2.0 | Veri validasyonu, request/response şemaları |
| **pydantic-settings** | ≥2.0 | `.env` dosyasından konfigürasyon |
| **python-jose** | ≥3.3 | JWT token oluşturma ve doğrulama |
| **passlib** | ≥1.7 | Şifre hashleme (`pbkdf2_sha256`) |
| **slowapi** | ≥0.1 | Rate limiting |
| **Alembic** | ≥1.14 | Veritabanı migration yönetimi |
| **uvicorn / gunicorn** | ≥0.30 | ASGI sunucu ve production worker |

### Frontend
| Teknoloji | Kullanım |
|-----------|----------|
| **HTML5** | Tek sayfa uygulama yapısı |
| **Tailwind CSS** (CDN) | Utility-first responsive tasarım |
| **Vanilla JavaScript** | Fetch API ile backend iletişimi |

### Veritabanı
| DB | Ortam |
|----|-------|
| **SQLite** | Geliştirme (sıfır konfigürasyon) |
| **PostgreSQL** | Üretim (önerilir) |

---

## 📂 Klasör Yapısı

```
feedback-board/
├── 📄 README.md                 ← Bu dosya
├── 📄 CONTRIBUTING.md           ← Katkı rehberi
├── 📄 LICENSE                   ← MIT lisansı
├── 📄 requirements.txt          ← Python bağımlılıkları
├── 📄 .env.example              ← Ortam değişkenleri şablonu
├── 📄 Dockerfile                ← Container image tanımı
├── 📄 docker-compose.yml        ← PostgreSQL + app local prod benzeri kurulum
├── 📄 alembic.ini               ← Alembic konfigürasyonu
├── 📄 .gitignore
│
├── 📁 alembic/                  ← Veritabanı migration dosyaları
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│
├── 📁 app/                      ← Backend (FastAPI)
│   ├── __init__.py
│   ├── main.py                  ← App factory, CORS, router kayıtları
│   ├── config.py                ← Pydantic Settings (.env okuma)
│   ├── database.py              ← SQLAlchemy engine & session
│   ├── dependencies.py          ← DI: get_db, get_current_user, require_admin
│   │
│   ├── 📁 models/               ← SQLAlchemy ORM modelleri
│   │   ├── __init__.py
│   │   ├── user.py              ← User tablosu
│   │   ├── feedback.py          ← Feedback tablosu
│   │   └── vote.py              ← Vote tablosu (UniqueConstraint)
│   │
│   ├── 📁 schemas/              ← Pydantic request/response şemaları
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── feedback.py
│   │   └── vote.py
│   │
│   ├── 📁 routers/              ← API endpoint tanımları
│   │   ├── __init__.py
│   │   ├── auth.py              ← /api/v1/auth/*
│   │   └── feedbacks.py         ← /api/v1/feedbacks/*
│   │
│   └── 📁 services/             ← İş mantığı katmanı
│       ├── __init__.py
│       ├── auth.py              ← JWT + bcrypt işlemleri
│       └── feedback.py          ← CRUD + vote toggle + sıralama
│
└── 📁 frontend/                 ← Frontend
  ├── landing.html             ← Public landing page
  └── index.html               ← Kanban board dashboard UI
```

---

## 🚀 Hızlı Başlangıç

### Gereksinimler

- **Python 3.11** veya üstü
- **pip** (Python paket yöneticisi)
- **Git** (versiyon kontrolü)

### 1. Projeyi Klonlayın

```bash
git clone https://github.com/Berke-Cimen/feedback-board.git
cd feedback-board
```

### 2. Sanal Ortam Oluşturun

```bash
# Sanal ortam oluştur
python -m venv venv

# Aktif et (Windows)
venv\Scripts\activate

# Aktif et (macOS / Linux)
source venv/bin/activate
```

### 3. Bağımlılıkları Yükleyin

```bash
pip install -r requirements.txt
```

### 4. Ortam Değişkenlerini Ayarlayın

```bash
# .env.example dosyasını kopyalayın
cp .env.example .env

# .env dosyasını düzenleyin (SECRET_KEY'i mutlaka değiştirin!)
```

### 5. Sunucuyu Başlatın

```bash
# Geliştirme modu (hot-reload)
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 5.1 Testleri Çalıştırın

```bash
pytest -q
```

### 5.2 İlk Admin Kullanıcıyı Oluşturun

```bash
python scripts/create_admin.py --email admin@example.com --password strongpass123 --full-name "System Admin"
```

### 5.3 Migration Çalıştırın

```bash
alembic upgrade head
```

### 5.4 Docker ile Çalıştırın

```bash
docker compose up --build
```

### 6. Tarayıcıda Açın

| URL | Açıklama |
|-----|----------|
| [http://localhost:8000](http://localhost:8000) | 🏠 Landing page |
| [http://localhost:8000/dashboard](http://localhost:8000/dashboard) | 🎨 Kanban Board UI |
| [http://localhost:8000/api/docs](http://localhost:8000/api/docs) | 📖 Swagger API Docs |
| [http://localhost:8000/api/redoc](http://localhost:8000/api/redoc) | 📘 ReDoc API Docs |
| [http://localhost:8000/api/health](http://localhost:8000/api/health) | 💚 Health Check |

---

## ⚙️ Ortam Değişkenleri

| Değişken | Varsayılan | Açıklama |
|----------|-----------|----------|
| `APP_ENV` | `development` | `development`, `test`, `production` |
| `APP_NAME` | `Feedback Board` | Uygulama adı |
| `DEBUG` | `false` | Debug modu |
| `DATABASE_URL` | `sqlite:///./feedback_board.db` | Veritabanı bağlantı URL'i |
| `SECRET_KEY` | `dev-secret-key...` | JWT imzalama anahtarı (**üretimde değiştirin!**) |
| `ALGORITHM` | `HS256` | JWT algoritması |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token geçerlilik süresi (dakika) |
| `CORS_ORIGINS` | `["http://localhost:8000"]` | İzin verilen CORS origin'leri |
| `CORS_ALLOW_METHODS` | `["GET","POST","PUT","DELETE","OPTIONS"]` | İzin verilen HTTP method'ları |
| `CORS_ALLOW_HEADERS` | `["Authorization","Content-Type"]` | İzin verilen request header'ları |

### Üretim İçin PostgreSQL

```env
DATABASE_URL=postgresql://user:password@localhost:5432/feedback_board
```

Alternatif `psycopg` sürücüsü ile:

```env
DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/feedback_board
```

## 🚢 Deployment

### Docker Image

```bash
docker build -t feedback-board .
docker run --rm -p 8000:8000 --env-file .env feedback-board
```

Container açılırken otomatik olarak `alembic upgrade head` çalışır ve ardından uygulama `gunicorn + uvicorn worker` ile başlatılır.

### Docker Compose

```bash
docker compose up --build
```

Bu kurulum şunları ayağa kaldırır:

- PostgreSQL 16
- FastAPI uygulaması

### CI

GitHub Actions workflow dosyası [`.github/workflows/ci.yml`](.github/workflows/ci.yml) altında bulunur. Her push ve pull request için:

- bağımlılıklar yüklenir
- `pytest -q` çalıştırılır
- temel backend regresyonları otomatik doğrulanır

## ✅ Doğrulama

Son doğrulanan durum:

- `pytest -q` sonucu: `5 passed`
- `alembic upgrade head` sonucu: başarılı
- `compileall app tests scripts alembic` sonucu: başarılı

---

## 📡 API Dokümantasyonu

Tüm endpoint'ler `/api/v1` prefix'i altındadır.

### 🔐 Kimlik Doğrulama (Auth)

| Method | Endpoint | Açıklama | Auth |
|--------|----------|----------|------|
| `POST` | `/api/v1/auth/register` | Yeni kullanıcı kaydı | ❌ |
| `POST` | `/api/v1/auth/login` | JWT token al | ❌ |
| `GET` | `/api/v1/auth/me` | Mevcut kullanıcı bilgisi | ✅ Bearer |

#### Kayıt Ol
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "Ahmet Yılmaz",
    "email": "ahmet@example.com",
    "password": "güçlü_şifre123"
  }'
```

**Yanıt (201):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "full_name": "Ahmet Yılmaz",
    "email": "ahmet@example.com",
    "role": "user",
    "avatar_url": null,
    "created_at": "2025-01-15T10:30:00Z"
  }
}
```

#### Giriş Yap
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "ahmet@example.com",
    "password": "güçlü_şifre123"
  }'
```

### 📝 Geri Bildirimler (Feedbacks)

| Method | Endpoint | Açıklama | Auth |
|--------|----------|----------|------|
| `GET` | `/api/v1/feedbacks` | Tüm geri bildirimleri listele | ❌ |
| `POST` | `/api/v1/feedbacks` | Yeni geri bildirim oluştur | ✅ |
| `GET` | `/api/v1/feedbacks/{id}` | Tekil geri bildirim | ❌ |
| `PUT` | `/api/v1/feedbacks/{id}` | Güncelle (yazar/admin) | ✅ |
| `DELETE` | `/api/v1/feedbacks/{id}` | Sil (yazar/admin) | ✅ |
| `PUT` | `/api/v1/feedbacks/{id}/status` | Durum değiştir | ✅ Admin |

#### Listeleme (Sıralama & Filtreleme)
```bash
# En çok oy alanlar
curl "http://localhost:8000/api/v1/feedbacks?sort=most_voted"

# En yeniler, sadece "bug" kategorisi
curl "http://localhost:8000/api/v1/feedbacks?sort=recent&category=bug"

# Metin arama
curl "http://localhost:8000/api/v1/feedbacks?search=karanlık+mod"

# Durum filtresi + sayfalama
curl "http://localhost:8000/api/v1/feedbacks?status=planned&page=1&per_page=20"
```

**Query Parametreleri:**

| Parametre | Tip | Varsayılan | Açıklama |
|-----------|-----|-----------|----------|
| `sort` | string | `most_voted` | `most_voted`, `recent`, `oldest`, `trending` |
| `status` | string | - | `open`, `under_review`, `planned`, `in_progress`, `completed` |
| `category` | string | - | `feature`, `bug`, `improvement`, `other` |
| `search` | string | - | Başlık ve açıklamada arama |
| `page` | int | `1` | Sayfa numarası |
| `per_page` | int | `50` | Sayfa başına öğe (max: 100) |

#### Yeni Geri Bildirim Oluştur
```bash
curl -X POST http://localhost:8000/api/v1/feedbacks \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -d '{
    "title": "Karanlık mod desteği eklensin",
    "description": "Göz yorgunluğunu azaltmak için karanlık tema seçeneği olmalı.",
    "category": "feature"
  }'
```

### 🗳️ Oylama (Votes)

| Method | Endpoint | Açıklama | Auth |
|--------|----------|----------|------|
| `POST` | `/api/v1/feedbacks/{id}/vote` | Oy ver / geri çek (toggle) | ✅ |
| `GET` | `/api/v1/feedbacks/{id}/votes` | Oy veren kullanıcılar | ❌ |

#### Oy Ver (Toggle)
```bash
# İlk çağrı: oy verir | İkinci çağrı: oyu geri çeker
curl -X POST http://localhost:8000/api/v1/feedbacks/1/vote \
  -H "Authorization: Bearer YOUR_TOKEN"
```

**Yanıt:**
```json
{
  "voted": true,
  "vote_count": 42
}
```

> 💡 **Toggle Pattern:** Aynı endpoint'e tekrar istek gönderirseniz oy otomatik olarak geri çekilir. Mükerrer oy mümkün değildir.

---

## 🗄️ Veritabanı Şeması

### Entity-Relationship Diyagramı

```
┌─────────────────────┐       ┌─────────────────────────────┐
│       USERS         │       │        FEEDBACKS             │
├─────────────────────┤       ├─────────────────────────────┤
│ id          (PK)    │──┐    │ id            (PK)          │
│ full_name           │  │    │ title                       │
│ email       (UQ)    │  ├───▶│ description                 │
│ hashed_password     │  │    │ category      (enum)        │
│ role        (enum)  │  │    │ status        (enum)        │
│ avatar_url          │  │    │ vote_count    (denormalized) │
│ created_at          │  │    │ user_id       (FK)──────────┘
│ updated_at          │  │    │ created_at                  │
└─────────────────────┘  │    │ updated_at                  │
                         │    └─────────────────────────────┘
                         │              │
                         │              │
                    ┌────┴──────────────┴───┐
                    │        VOTES          │
                    ├───────────────────────┤
                    │ id           (PK)     │
                    │ user_id      (FK) ────┘
                    │ feedback_id  (FK) ────┘
                    │ created_at            │
                    ├───────────────────────┤
                    │ UQ(user_id,           │
                    │    feedback_id)       │
                    └───────────────────────┘
```

### Tablolar

#### `users`
| Kolon | Tip | Kısıtlama |
|-------|-----|-----------|
| `id` | Integer | PK, Auto-increment |
| `full_name` | String(100) | NOT NULL |
| `email` | String(255) | UNIQUE, NOT NULL, INDEX |
| `hashed_password` | String(255) | NOT NULL |
| `role` | Enum(`user`, `admin`) | DEFAULT `user` |
| `avatar_url` | String(500) | NULLABLE |
| `created_at` | DateTime(tz) | DEFAULT utcnow |
| `updated_at` | DateTime(tz) | ON UPDATE utcnow |

#### `feedbacks`
| Kolon | Tip | Kısıtlama |
|-------|-----|-----------|
| `id` | Integer | PK, Auto-increment |
| `title` | String(200) | NOT NULL |
| `description` | Text | NOT NULL |
| `category` | Enum(`feature`, `bug`, `improvement`, `other`) | DEFAULT `feature` |
| `status` | Enum(`open`, `under_review`, `planned`, `in_progress`, `completed`) | DEFAULT `open` |
| `vote_count` | Integer | DEFAULT 0 (denormalized) |
| `user_id` | Integer | FK → users.id |
| `created_at` | DateTime(tz) | DEFAULT utcnow |
| `updated_at` | DateTime(tz) | ON UPDATE utcnow |

#### `votes`
| Kolon | Tip | Kısıtlama |
|-------|-----|-----------|
| `id` | Integer | PK, Auto-increment |
| `user_id` | Integer | FK → users.id |
| `feedback_id` | Integer | FK → feedbacks.id (CASCADE) |
| `created_at` | DateTime(tz) | DEFAULT utcnow |
| — | — | **UNIQUE(user_id, feedback_id)** |

> 🔑 `votes` tablosundaki `UniqueConstraint` mükerrer oyları veritabanı seviyesinde engeller.

---

## 🔒 Güvenlik

Bu projede uygulanan güvenlik önlemleri:

| Katman | Önlem | Açıklama |
|--------|-------|----------|
| **Kimlik Doğrulama** | JWT Bearer Token | `python-jose` ile HS256 imzalı tokenlar |
| **Şifre Güvenliği** | PBKDF2-SHA256 Hashing | `passlib` ile tek yönlü hash (salt dahil) |
| **Rate Limiting** | SlowAPI | Auth, feedback oluşturma ve vote endpoint'lerinde limit uygulanır |
| **Yetkilendirme** | Role-Based Access | `user` ve `admin` rolleri, endpoint bazlı kontrol |
| **Mükerrer Oy** | DB UniqueConstraint | `(user_id, feedback_id)` çifti tekrarlanamaz |
| **Input Doğrulama** | Pydantic v2 | Tüm girdiler tip ve uzunluk kontrolünden geçer |
| **SQL Injection** | SQLAlchemy ORM | Parametreli sorgular, ham SQL yok |
| **CORS** | FastAPI Middleware | Yapılandırılabilir origin listesi |
| **XSS Koruması** | Frontend escaping | `escHtml()` ile kullanıcı girdileri sanitize edilir |

### Üretim İçin Ek Öneriler

```bash
# 1. Güçlü SECRET_KEY oluşturun
python -c "import secrets; print(secrets.token_urlsafe(64))"

# 2. DEBUG=false olarak ayarlayın
# 3. CORS_ORIGINS'i sadece kendi domain'inizle sınırlayın
# 4. PostgreSQL kullanın
# 5. HTTPS zorunlu kılın (reverse proxy ile)
# 6. Docker/CI akışını kendi ortamınıza göre uyarlayın
```

---

## 🤝 Katkıda Bulunma

Her türlü katkıya açığız! 🎉

### Katkı Adımları

1. **Fork** edin → Repository'nin kendi kopyasını oluşturun
2. **Branch** açın → `git checkout -b feature/harika-ozellik`
3. **Geliştirin** → Kodunuzu yazın ve test edin
4. **Commit** yapın → `git commit -m "feat: harika özellik eklendi"`
5. **Push** edin → `git push origin feature/harika-ozellik`
6. **Pull Request** açın → Değişikliklerinizi açıklayın

### Commit Mesaj Kuralları

[Conventional Commits](https://www.conventionalcommits.org/) standardını kullanıyoruz:

| Prefix | Açıklama |
|--------|----------|
| `feat:` | Yeni özellik |
| `fix:` | Hata düzeltme |
| `docs:` | Dokümantasyon |
| `style:` | Kod stili (formatting) |
| `refactor:` | Kod yeniden düzenleme |
| `test:` | Test ekleme/düzenleme |
| `chore:` | Bakım işleri |

### Geliştirme Ortamı

```bash
# 1. Fork + clone
git clone https://github.com/Berke-Cimen/feedback-board.git
cd feedback-board

# 2. Sanal ortam
python -m venv venv
source venv/bin/activate  # veya: venv\Scripts\activate

# 3. Bağımlılıklar
pip install -r requirements.txt

# 4. Geliştirme sunucusu
uvicorn app.main:app --reload
```

### Katkı Alanları

- 🐛 **Bug fix** — Hata raporlayın veya düzeltin
- ✨ **Feature** — Yeni özellik önerileri
- 📖 **Docs** — Dokümantasyon iyileştirmeleri
- 🎨 **UI/UX** — Arayüz geliştirmeleri
- 🧪 **Tests** — Test coverage artırma
- 🌐 **i18n** — Çoklu dil desteği

---

## 📄 Lisans

Bu proje [MIT Lisansı](LICENSE) altında lisanslanmıştır. Özgürce kullanabilir, değiştirebilir ve dağıtabilirsiniz.

---

<div align="center">

**⭐ Projeyi beğendiyseniz yıldız vermeyi unutmayın!**

[Hata Bildir](https://github.com/Berke-Cimen/feedback-board/issues) · [Özellik İste](https://github.com/Berke-Cimen/feedback-board/issues) · [Tartışma](https://github.com/Berke-Cimen/feedback-board/discussions)

</div>
