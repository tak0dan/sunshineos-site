FROM nginx:1.28-alpine
COPY engine/nginx.conf /etc/nginx/nginx.conf
COPY index.html release.json editions.json .nojekyll /usr/share/nginx/html/
COPY assets/ /usr/share/nginx/html/assets/
COPY download/ /usr/share/nginx/html/download/
COPY editions/ /usr/share/nginx/html/editions/
COPY releases/ /usr/share/nginx/html/releases/
COPY suns/ /usr/share/nginx/html/suns/
COPY uk/ /usr/share/nginx/html/uk/
