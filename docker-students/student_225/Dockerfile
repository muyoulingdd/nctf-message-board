FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update &&     apt-get install -y software-properties-common gnupg ca-certificates &&     add-apt-repository -y ppa:ondrej/php &&     apt-get update &&     apt-get install -y         apache2         libapache2-mod-php5.6         php5.6         php5.6-mysql         mariadb-server     && apt-get clean     && rm -rf /var/lib/apt/lists/*
COPY ./say/ /var/www/html/say/
COPY init.sql /init.sql
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh
EXPOSE 80
ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
