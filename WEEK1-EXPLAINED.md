# InfraGuard Week 1 — Samajhna (tumhare study format mein)

Har term ke saath 📌 **English definition** (asan alfaaz, properly describe karke) aur 👉 **asan Roman Urdu**. Sirf zaroori cheezein — izafi tafseel nahi.

## Terms

**1. Microservice**
📌 "A microservice is a small, independent service that does one job well, and talks to other services over the network — instead of one big app doing everything."
👉 Chhoti independent service jo ek kaam karti hai aur doosri services se network pe baat karti hai — ek bara app sab kuch karne ke bajaye.

**2. Container**
📌 "A container is a small, isolated box that runs one application together with everything it needs, so it runs the same way on any computer."
👉 Ek chhota band dabba — app + uski zaroorat ki har cheez andar, to kisi bhi computer pe waisa hi chale.

**3. Image**
📌 "An image is the ready-made template that a container is built from. You build an image once from a Dockerfile, and you can run as many containers from it as you want."
👉 Container banane ka tayyar saancha — ek dafa image banti hai, phir us se jitne marzi containers chala lo.

**4. Docker network**
📌 "A Docker network is a private network that lets containers find and talk to each other by name, without using IP addresses."
👉 Containers ki private network — containers ek doosre ko **naam** se dhundhte hain, IP se nahi.

**5. Environment variable**
📌 "An environment variable is a setting passed to a running program from outside its code — like an address it should use — so the same code works in different places without being changed."
👉 Code ke bahar se di hui setting — jaise API ka address — taake wahi code har jagah bina badle chale.

**6. API**
📌 "An API is a way for one program to ask another program for something over HTTP — here, the web page asks the quotes-api for a quote, and gets JSON back."
👉 Ek program ka doosre program se HTTP pe kuch mangna — yahan web page quotes-api se quote mangta hai aur JSON mein jawab milta hai.

**7. JSON**
📌 "JSON is a simple text format for sending data between programs — pairs of names and values, like {\"quote\": \"...\", \"author\": \"...\"}."
👉 Programs ke darmiyan data bhejne ka simple text format — naam aur value ke jode.

**8. Port mapping (-p 8080:8000)**
📌 "Port mapping connects a port on your computer to a port inside the container. In -p 8080:8000, 8080 is your computer's port and 8000 is the container's port."
👉 Apne computer ka port container ke port se jorna. `-p 8080:8000` mein 8080 tumhara port hai, 8000 container ka.

## Har file kya karti hai

**quotes-api/app.py** — Flask app. `QUOTES` list mein 10 quotes hain (motivation / learning / life). `/quote` ek random quote JSON mein deta hai; `?category=motivation` likho to sirf us category se deta hai. `/health` sirf `{"status": "ok"}` deta hai taake pata chale service zinda hai. `host="0.0.0.0"` is liye hai ke container ke bahar se bhi reachable ho.

**quotes-api/Dockerfile** — `FROM python:3.12-slim` (halki Python base image) → `WORKDIR /app` → requirements copy karke `pip install` → `app.py` copy → `EXPOSE 5000` → `CMD ["python", "app.py"]` (container chalte hi API start).

**web/app.py** — Flask app. `QUOTES_URL` environment variable se API ka address parhta hai (default `http://127.0.0.1:5000/quote` — sirf local run ke liye; Docker mein `-e QUOTES_URL=http://quotes-api:5000/quote` set hota hai). Page kholne pe API ko 5-second timeout ke saath call karta hai; agar API jawab na de to friendly message dikhata hai, crash nahi hota.

**web/templates/index.html** — Ek simple page: quote, author, category dropdown, "New quote" button.

**web/Dockerfile** — Waisa hi pattern: Python base → requirements (Flask + requests) → `app.py` + `templates/` copy → `EXPOSE 8000` → start.

## Review mein poochhe ja sakne wale sawal (chhote jawab)

**Q: Do services kyun banaye, ek app kyun nahi?**
A: Yehi microservices ka idea hai — har service ek kaam kare, alag se badli ya dobara start ki ja sake.

**Q: Web API ko kaise dhundhta hai?**
A: Container ke **naam** se — `http://quotes-api:5000/quote` — dono ek hi Docker network `infraguard` pe hain, is liye naam se mil jata hai, IP ki zaroorat nahi.

**Q: API ka URL hardcode kyun nahi?**
A: Kyunke environment variable `QUOTES_URL` se ata hai — local run pe localhost, Docker mein container ka naam; code badle baghair dono jagah chalta hai.

**Q: API band ho jaye to kya hoga?**
A: Page crash nahi hota — "Quotes are unavailable right now" wala friendly message ata hai (5-second timeout ke saath).

**Q: Dockerfile mein har line kya karti hai?**
A: `FROM` = base image; `WORKDIR` = andar ka folder; `COPY` = files daalo; `RUN` = build ke waqt install; `EXPOSE` = port batana; `CMD` = container chalte hi kya chalana hai.

## Honest note (apne liye)

Ye code Level ne tumhari direction mein likha hai — jaise SalesNet mein hua tha. Tum isay **explain aur defend kar sakte ho** (upar wali explanation isi liye hai), lekin ye mat kehna ke tumne Python haath se likha hai. Agar reviewer poochhe ke code kis ne likha, to sach ye hai: tumne design aur requirements decide kiye, implementation AI-assisted hai.
