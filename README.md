# Beauty School

Образовательный центр бьюти-специалистов и преподавателей Ксении Подшиваловой.
Django-сайт с каталогом курсов, личными кабинетами клиента / преподавателя /
администратора, чатом поддержки, генерацией PDF-сертификатов, бесплатным
мини-курсом и автоматической email-рассылкой через Resend.

---

## Состав архива

```
beauty-school/
├── app/                     конфигурация проекта (settings, urls, email_backend)
├── main/ catalog/ users/
├── orders/ reviews/ schedules/
├── chat/ certificates/
├── free_course/             Django-приложения по предметным областям
├── static/                  CSS, JS, картинки, иконки
├── media/                   пользовательские файлы (аватары, PDF-сертификаты)
├── manage.py
├── requirements.txt         список зависимостей
├── _seed_demo.py            скрипт наполнения демо-данными
├── db_seed.json             дамп базы с демо-данными (JSON, loaddata)
├── .env                     переменные окружения (уже заполнены)
├── .env.example             шаблон без секретов
├── .gitignore
└── README.md
```

---

## Запуск на своей машине

### 1. Предварительно

Нужны установленные:
- Python 3.12 или новее;
- PostgreSQL 14 или новее (сервер запущен локально).

### 2. Создать базу данных PostgreSQL

```
CREATE DATABASE beauty_center_db;
CREATE USER postgres WITH PASSWORD '12345678';
GRANT ALL PRIVILEGES ON DATABASE beauty_center_db TO postgres;
```

Параметры подключения менять в `app/settings.py`, раздел `DATABASES`.

### 3. Распаковать архив, создать виртуальное окружение

```
cd beauty-school
python -m venv .venv
.venv\Scripts\activate        # Windows
# либо: source .venv/bin/activate     # Linux/Mac
pip install -r requirements.txt
```

### 4. Применить миграции и загрузить данные

```
python manage.py migrate
python manage.py loaddata db_seed.json
```

В базу попадут:
- три demo-пользователя (`demo_client`, `demo_teacher`, `demo_admin`,
  пароль у всех — `demopass123`);
- три курса с тарифами, программой и картинками;
- отзывы, FAQ, расписание, сертификат.

Если нужно пересоздать демо-контент с нуля — запустите
`python _seed_demo.py` (скрипт чистит старые demo-данные и создаёт их заново).

### 5. Запустить сервер

```
python manage.py runserver
```

Сайт будет доступен на http://127.0.0.1:8000/.

---

## Переменные окружения (`.env`)

Файл `.env` лежит в корне проекта и содержит:

- `RESEND_API_KEY` — ключ сервиса Resend для отправки писем.
- `DEFAULT_FROM_EMAIL` — адрес, с которого уходят письма.
- `ADMIN_NOTIFICATION_EMAIL` — почта, на которую приходят уведомления
  о новых заявках, отзывах, запросах звонка.
- `SITE_URL` — абсолютный адрес сайта (используется в ссылках внутри писем).

Файл `.env` **не коммитится в git** (прописан в `.gitignore`). Если
захотите переключить отправку писем на другой аккаунт Resend — просто
замените значения в `.env` и перезапустите сервер.

---

## Учётные записи в демо-данных

| Роль | Логин | Пароль | Что увидит |
|---|---|---|---|
| Клиент | `demo_client` | `demopass123` | ЛК с курсами, сертификатом, отзывом, чатом |
| Преподаватель | `demo_teacher` | `demopass123` | Своё расписание и список учеников |
| Администратор | `demo_admin` | `demopass123` | Дашборд, статистика, CSV-экспорты, Django Admin |

---

## Что настроить перед публикацией в интернет

1. В `app/settings.py` → `DEBUG = False`, корректный `SECRET_KEY` из `.env`,
   заполнить `ALLOWED_HOSTS` своим доменом.
2. Если нужна отправка писем клиентам (а не только админу), верифицировать
   свой домен в Resend и сменить `DEFAULT_FROM_EMAIL` на адрес этого домена.
3. Запустить `python manage.py collectstatic` и отдавать `/static/` и
   `/media/` через nginx.
4. Настроить HTTPS (сертификат Let's Encrypt / другой).

---

## Структура проекта (кратко)

```
app/                         корневая конфигурация Django
main/                        главная, формы, статические страницы,
                             email-шаблоны (main/emails.py)
catalog/                     курсы, тарифы, оформление заказа
orders/                      заказы, прогресс ученика по урокам
users/                       пользователи, аутентификация, ЛК,
                             админ-дашборд, CSV-выгрузки
reviews/                     отзывы с модерацией
schedules/                   офлайн-расписание и бронирования
chat/                        встроенный чат поддержки (polling)
certificates/                PDF-сертификаты на ReportLab
free_course/                 бесплатный мини-курс с тестами
```
