# nanakulidzhanova.studio

Одностраничный лендинг студии Наны Кулиджановой. Без сборки: `index.html` + `CNAME`.

## Публикация на GitHub Pages
1. Репозиторий → Settings → Pages.
2. Source: Deploy from a branch, ветка `main`, папка `/ (root)`.
3. Custom domain: `nanakulidzhanova.studio` → Save.
4. Когда DNS обновится, включить Enforce HTTPS.

## DNS у регистратора домена
Домен `.studio`, корневой (apex). Записи для GitHub Pages:

| Тип | Имя / Host | Значение |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| AAAA | @ | 2606:50c0:8000::153 |
| AAAA | @ | 2606:50c0:8001::153 |
| AAAA | @ | 2606:50c0:8002::153 |
| AAAA | @ | 2606:50c0:8003::153 |
| CNAME | www | <логин-GitHub>.github.io |

Удалить старые A, AAAA и CNAME-записи на `@` и `www`, если они есть. Обновление DNS занимает от нескольких минут до 24 часов.

## Фото
Положить файлы в папку `img/` и в карточках заменить графическую заглушку (`<div class="scene">…</div>`) на `<img src="img/имя.jpg" alt="Описание">`.
