flowchart LR
    User([Пользователь]) -->|HTTP / DNS| LB[AWS Load Balancer]
    LB --> SVC[Kubernetes Service :80]

    subgraph K8s [Kubernetes Cluster — 2 AZ]
        subgraph AZ1 [Zone eu-central-1a]
            P1[Pod notes-app #1]
            P2[Pod notes-app #2]
        end
        subgraph AZ2 [Zone eu-central-1b]
            P3[Pod notes-app #3]
        end
        HPA[HPA 3..6 replicas] -.-> P1 & P2 & P3
    end

    SVC --> P1 & P2 & P3

    subgraph Data [Управляемые хранилища]
        PG_M[(RDS PostgreSQL Primary\neu-central-1a)]
        PG_S[(RDS PostgreSQL Standby\neu-central-1b)]
        PG_M <-->|Синхронная репликация| PG_S
        S3[(AWS S3 Bucket\nVersioning Enabled)]
    end

    P1 & P2 & P3 -->|SQL: notes, attachments| PG_M
    P1 & P2 & P3 -->|S3 API: upload / presigned URL| S3
    User -.->|Скачивание по Presigned URL| S3

    GH[GitHub Actions CI/CD] -->|Push image| GHCR[(GHCR Registry)]
    GH -->|kubectl rollout| K8s
    K8s & Data -->|Logs & Metrics| MON[CloudWatch / Metrics]
