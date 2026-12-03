# Deploy ke VPS: Nginx Config untuk Docker

## 15. Nginx Config untuk Docker

```nginx
# nginx/nginx.conf
upstream django {
    server web:8000;
}

server {
    listen 80;
    server_name app.example.com;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name app.example.com;

    ssl_certificate /etc/letsencrypt/live/app.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/app.example.com/privkey.pem;

    client_max_body_size 20M;

    location /static/ {
        alias /app/staticfiles/;
    }

    location / {
        proxy_pass http://django;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 16. Operasional Docker Compose

```bash
# Development
docker compose up -d
docker compose logs -f web
docker compose exec web uv run python manage.py createsuperuser   # development (ada uv)
docker compose -f docker-compose.yml -f docker-compose.prod.yml exec web python manage.py createsuperuser   # production

# Production
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build

# Deploy update: migrasi sebagai job sekali jalan, lalu rebuild + restart
docker compose -f docker-compose.yml -f docker-compose.prod.yml run --rm web python manage.py migrate --noinput
docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build web celery_worker celery_beat

# Lihat resource usage
docker stats

# Backup database dari container
docker compose exec db pg_dump -U $DB_USER $DB_NAME | gzip > backup_$(date +%Y%m%d).sql.gz
```

## 17. CI/CD — GitHub Actions untuk Docker

```yaml
# .github/workflows/deploy.yml
name: Deploy to VPS

on:
  push:
    tags: ["v*"]   # deploy hanya untuk tag rilis, bukan setiap push ke main

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Deploy via SSH
        # Action pihak ketiga: patok ke commit SHA (bukan tag yang bisa dipindah), mis. appleboy/ssh-action@<sha>
        uses: appleboy/ssh-action@v1
        with:
          host: ${{ secrets.VPS_HOST }}
          username: ${{ secrets.VPS_USER }}
          key: ${{ secrets.VPS_SSH_KEY }}
          script: |
            set -e
            cd /home/appuser/apps/myapp
            git fetch --tags origin && git checkout --detach "${{ github.ref_name }}"
            docker compose -f docker-compose.yml -f docker-compose.prod.yml build
            docker compose -f docker-compose.yml -f docker-compose.prod.yml run --rm web python manage.py migrate --noinput
            docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d
            docker image prune -f
```

## 19. Kapan Pertimbangkan Kubernetes

- Traffic sudah butuh **auto-scaling horizontal** berdasarkan load real-time
- Sudah ada **lebih dari 3-4 produk** yang perlu orchestration terpusat
- Tim sudah punya kapasitas untuk maintain kompleksitas K8s (cluster, networking, RBAC)
- Butuh **zero-downtime deployment** dengan rolling update otomatis di banyak node

## 20. Konsep Dasar yang Perlu Dipahami

```
Cluster
└── Node (server fisik/VM)
    └── Pod (instance container, unit terkecil)
        └── Container (Django, Celery, dll)

Deployment    → mengelola replika Pod, rolling update
Service       → expose Pod ke network (ClusterIP, NodePort, LoadBalancer)
Ingress       → routing HTTP/HTTPS dari luar cluster (mirip Nginx)
ConfigMap     → konfigurasi non-sensitif
Secret        → data sensitif (password, API key)
PVC           → Persistent Volume Claim, storage yang survive restart Pod
HPA           → Horizontal Pod Autoscaler, scale otomatis berdasar CPU/memory
```

## 21. Contoh Dasar — Deployment Django

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: myapp-web
spec:
  replicas: 3
  selector:
    matchLabels:
      app: myapp-web
  template:
    metadata:
      labels:
        app: myapp-web
    spec:
      containers:
        - name: web
          image: registry.example.com/myapp:1.3.0   # tag versi, bukan latest, agar rollout undo jelas
          ports:
            - containerPort: 8000
          envFrom:
            - secretRef:
                name: myapp-secrets
          resources:
            requests:
              memory: "256Mi"
              cpu: "250m"
            limits:
              memory: "512Mi"
              cpu: "500m"
          readinessProbe:
            httpGet:
              path: /health/
              port: 8000
            initialDelaySeconds: 5
            periodSeconds: 10
---
apiVersion: v1
kind: Service
metadata:
  name: myapp-web-service
spec:
  selector:
    app: myapp-web
  ports:
    - port: 80
      targetPort: 8000
  type: ClusterIP
```

```yaml
# k8s/hpa.yaml — Auto-scaling berdasar CPU
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: myapp-web-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: myapp-web
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

```yaml
# k8s/ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: myapp-ingress
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
spec:
  tls:
    - hosts: ["app.example.com"]
      secretName: myapp-tls
  rules:
    - host: app.example.com
      http:
        paths:
          - path: /
            pathType: Prefix
            backend:
              service:
                name: myapp-web-service
                port:
                  number: 80
```

```bash
# Operasional dasar
kubectl apply -f k8s/
kubectl get pods
kubectl logs -f deployment/myapp-web
kubectl rollout restart deployment/myapp-web   # deploy update
kubectl rollout undo deployment/myapp-web      # rollback
```

## 22. Opsi Managed Kubernetes (Jika Saatnya Tiba)

| Provider | Catatan |
|---|---|
| DigitalOcean Kubernetes (DOKS) | Termudah untuk tim kecil, harga predictable |
| Civo / Vultr Kubernetes Engine | Alternatif lebih murah, region Asia tersedia |
| Self-managed (k3s) | Lightweight K8s, bisa jalan di VPS yang sudah ada |

> Untuk transisi awal, **k3s** (Kubernetes ringan) di atas VPS yang sudah ada adalah jalan paling masuk akal — tidak perlu pindah provider, tinggal install di server existing.

---

## 23. Tabel Keputusan: Pilih Jalur Mana

| Kondisi | Rekomendasi |
|---|---|
| Single VPS, traffic rendah-sedang, tim 1-2 orang | **Bare-metal + systemd** |
| Butuh konsistensi dev/staging/prod, deploy ke banyak VPS berbeda | **Docker Compose** |
| Produk baru yang belum punya infra | **Docker Compose** (lebih portable untuk migrasi nanti) |
| Traffic tidak terduga, butuh scale otomatis | **Kubernetes** (mulai dari k3s) |
| Sudah ada 5+ microservice yang saling terhubung | **Kubernetes** |

---

