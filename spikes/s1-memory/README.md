# Spike S1: memory of the databases and Keycloak

Throwaway experiment for S1 in the [M0 spec](../../docs/specs/m0-foundation.md).

**Question:** can each founder's laptop run the full set of databases and Keycloak next to normal work?

**Status:** done. Measured on both laptops on 2026-12-30.

## Finding (2026-12-30)

Six PostgreSQL containers and Keycloak used **0.8 GiB idle** on both laptops. Under combined load they used **1.5 GiB on the larger laptop and 1.7 GiB on the 16 GB one**. The limits allow at most 2.5 GiB. On each laptop, nothing was killed for lack of memory and all 6,000 measured logins succeeded.

### Larger laptop

Memory from `docker stats`, in MiB:

| Container | Limit | Idle, empty | During logins | Logins and database load | After the load |
|---|---:|---:|---:|---:|---:|
| keycloak | 1024 | 601 | 690 | 724 | 723 |
| keycloak-db | 256 | 58 | 64 | 70 | 72 |
| user-log-db | 256 | 59 | 59 | 120 | 126 |
| nutrition-db (pgvector) | 256 | 30 | 31 | 115 | 123 |
| profile-db | 256 | 30 | 30 | 157 | 169 |
| meal-plan-db | 256 | 31 | 31 | 157 | 169 |
| activity-db | 256 | 30 | 30 | 157 | 169 |
| **Total** | **2560** | **839** | **935** | **1499** | **1550** |

- Keycloak is about half of the total. Its kernel-recorded peak was 732 MiB, below its 1 GiB limit.
- Memory stays in use after the load ends, so plan with the "after the load" column, not the idle one.
- The five service databases did reach their 256 MiB limit. `docker stats` leaves out most of the file cache, which the kernel counts. The kernel reclaimed cache each time, with no out-of-memory event (`oom` and `oom_kill` were 0 in every container).
- Available memory on the laptop fell from 18.3 GiB before the start to 17.1 GiB after the load. This is a rough check, because other programs were running.

### 16 GB laptop

Run by the other founder with the same files and limits ([full report](https://github.com/MiuMiuLabs/Healthify/pull/4#issuecomment-8227281070)). Memory from `docker stats`, in MiB:

| Container | Limit | Idle, empty | During logins | Logins and database load | After the load |
|---|---:|---:|---:|---:|---:|
| keycloak | 1024 | 578 | 672 | 680 | 682 |
| keycloak-db | 256 | 61 | 73 | 80 | 80 |
| user-log-db | 256 | 35 | 38 | 187 | 185 |
| nutrition-db (pgvector) | 256 | 35 | 38 | 186 | 182 |
| profile-db | 256 | 35 | 38 | 206 | 190 |
| meal-plan-db | 256 | 35 | 38 | 205 | 189 |
| activity-db | 256 | 35 | 38 | 201 | 186 |
| **Total** | **2560** | **815** | **933** | **1744** | **1695** |

- Under load the total is about 0.25 GiB higher than on the larger laptop, all of it in the service databases. The cause was not investigated.
- Keycloak's kernel-recorded peak was 708 MiB. `oom` and `oom_kill` were 0 in every container.
- Available memory fell from 8.1 GiB before the start to 7.3 GiB after the load, with everyday programs open. This is a rough check.

## Not covered

- **The Python services and ai-brain.** They do not exist yet and need their own room on top of these numbers.
- Real data and queries. The load was the generic `pgbench` one. Vector search in `nutrition-db` was not exercised, and large vector indexes may need more memory.
- The browser login flow. The test uses the password grant, which covers password checks and token issuing but not the login pages.
- Long runs. Each load lasted 45 seconds or less.

## What it means for the decisions

- **D17 and ADR 0001 (Recommendation):** keep one PostgreSQL per service for now. Memory on the two laptops gives no reason to revisit it.
- **ADR 0003 (Recommendation):** 1 GiB is a workable development limit for Keycloak at this load.
- **Thresholds:** the founders set them separately, in the [decision log](../../docs/decision-log.md). An earlier observation on the 16 GB laptop showed only 4.4 GB available with everyday programs open (M0 spec, S1). On such a day, 1.7 GiB would leave under 3 GiB for the Python services, ai-brain and everything else.

## Method

- **Larger laptop:** AMD Ryzen 7 7735HS, 16 threads, 26 GiB of memory visible to Linux, Debian 12, Docker 29.10.2. Unrelated containers and programs were running.
- **16 GB laptop:** Intel Core i7-12700K, 20 threads, 15.4 GiB visible to Linux, Docker 29.10.2. Everyday programs were open and no other containers were running.
- **Versions:** PostgreSQL 18.7, pgvector 0.8.7, Keycloak 26.8.4. PostgreSQL used its default settings (`shared_buffers` 128 MB). Swap was off for the containers.
- **Logins:** 3,000 per run, 5 at a time, 40 seconds per run on the larger laptop and about 30 on the 16 GB one. One run on its own, one together with the database load.
- **Database load:** 1,000,000 `pgbench` rows in each of the five service databases, then 5 clients at 200 transactions per second for 45 seconds in all five at once.
- The columns are single samples, not averages.

## Repeat it

Do not change the limits, or the results cannot be compared. Run each command from this folder.

1. Note the available memory: `free -m`
2. Start: `docker compose up -d --build`
3. Wait until `docker compose logs keycloak` shows "Bootstrap completed". Logins sent before that fail with code `000`.
4. Idle: `docker stats --no-stream`
5. Logins: `docker compose run --rm -e LOGINS=3000 login-load`, with `docker stats --no-stream` in a second terminal while it runs. Every login must return `200`.
6. Database load, for each of `user-log-db`, `nutrition-db`, `profile-db`, `meal-plan-db` and `activity-db`:
   - `docker compose exec -T user-log-db pgbench -U spike -i -s 10 -q spike`
   - `docker compose exec -T user-log-db pgbench -U spike -n -c 5 -R 200 -T 45 spike`
7. Measure again with `docker stats --no-stream`, and note the available memory with `free -m`.
8. Remove everything: `docker compose --profile load down --volumes --rmi local`

## Safety

No port is published, the networks have no internet access and there is no real data. That is the only reason the databases accept connections without a password and the test user has a dummy password in `realm.json`. Never copy either into a service.
