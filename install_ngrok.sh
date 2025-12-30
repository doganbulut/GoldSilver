#!/bin/bash

# Renkler
GREEN='\033[0;32m'
NC='\033[0m' # No Color

echo -e "${GREEN}>>> Ngrok Kurulumu Başlıyor...${NC}"

# 1. Gerekli paketleri güncelle ve curl yükle
sudo apt update
sudo apt install -y curl

# 2. Ngrok GPG anahtarını ekle
curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null

# 3. Ngrok repository'sini ekle
echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list

# 4. Ngrok'u yükle
sudo apt update
sudo apt install -y ngrok

echo -e "${GREEN}>>> Ngrok Yüklendi! Versiyon:${NC}"
ngrok version

# 5. Auth Token Yapılandırması
AUTH_TOKEN=$1

if [ -z "$AUTH_TOKEN" ]; then
    echo ""
    echo -e "${GREEN}Lütfen Ngrok Dashboard'dan aldığınız AUTH TOKEN'ı yapıştırın ve Enter'a basın:${NC}"
    echo "(Token almak için: https://dashboard.ngrok.com/get-started/your-authtoken)"
    read AUTH_TOKEN
fi

if [ -z "$AUTH_TOKEN" ]; then
    echo "Hata: Token girilmedi!"
    exit 1
fi

ngrok config add-authtoken $AUTH_TOKEN

# 6. Servis Dosyası Oluştur (Otomatik Başlatma İçin)
echo -e "${GREEN}>>> Ngrok Sistem Servisi Oluşturuluyor...${NC}"

# Domain Configuration
# CHANGE THIS to your static domain or pass it as the second argument ($2)
DOMAIN=${2:-"your-static-domain.ngrok-free.dev"} 

if [ "$DOMAIN" == "your-static-domain.ngrok-free.dev" ]; then
    echo -e "${GREEN}Uyarı: Domain ayarlanmamış. Varsayılan placeholder kullanılıyor.${NC}"
    echo "Lütfen scripti şu şekilde çalıştırın: ./install_ngrok.sh <TOKEN> <DOMAIN>"
    # Optional: read domain here? No, let's keep it simple.
fi

sudo bash -c "cat > /etc/systemd/system/ngrok.service <<EOF
[Unit]
Description=Ngrok Tunnel Service
After=network.target

[Service]
User=$USER
ExecStart=/usr/bin/ngrok http --domain=${DOMAIN} 5000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF"

# 7. Servisi Başlat
sudo systemctl daemon-reload
sudo systemctl enable ngrok
sudo systemctl start ngrok

echo -e "${GREEN}>>> Kurulum Tamamlandı!${NC}"
echo "Ngrok servisi çalışıyor. Web arayüzüne şu adresten ulaşabilirsiniz:"
echo "👉 https://${DOMAIN}"
