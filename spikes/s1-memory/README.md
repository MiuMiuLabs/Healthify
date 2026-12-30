# Spike S1: memory of the databases and Keycloak

Throwaway experiment for S1 in the [M0 spec](../../docs/specs/m0-foundation.md).

**Question:** can each founder's laptop run the full set of databases and Keycloak next to normal work?

**Status:** measured on the larger laptop (2026-12-30). The short run on the 16 GB laptop is still open.

## Finding (2026-12-30)

Six PostgreSQL containers and Keycloak used **0.8 GiB idle** and **1.5 GiB under combined load**. The limits allow at most 2.5 GiB. Nothing was killed for lack of memory, and all 6,000 measured logins succeeded.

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

## Not covered

- **The Python services and ai-brain.** They do not exist yet and need their own room on top of these numbers.
- The 16 GB laptop.
- Real data and queries. The load was the generic `pgbench` one. Vector search in `nutrition-db` was not exercised, and large vector indexes may need more memory.
- The browser login flow. The test uses the password grant, which covers password checks and token issuing but not the login pages.
- Long runs. Each load lasted 40 to 45 seconds.

## What it means for the decisions

- **D17 and ADR 0001 (Recommendation):** keep one PostgreSQL per service for now. Memory on this laptop gives no reason to revisit it. Confirm after the run on the 16 GB laptop.
- **ADR 0003 (Recommendation):** 1 GiB is a workable development limit for Keycloak at this load.
- **Thresholds:** still for both founders to decide. The 16 GB laptop had 4.4 GB available with everyday programs open (M0 spec, S1), so 1.5 GiB would fit but leave under 3 GiB for the Python services, ai-brain and everything else.

## Method

- **Machine:** AMD Ryzen 7 7735HS, 16 threads, 26 GiB of memory visible to Linux, Debian 12, Docker 29.10.2. Unrelated containers and programs were running.
- **Versions:** PostgreSQL 18.7, pgvector 0.8.7, Keycloak 26.8.4. PostgreSQL used its default settings (`shared_buffers` 128 MB). Swap was off for the containers.
- **Logins:** 3,000 per run, 5 at a time, 40 seconds per run (about 75 per second). One run on its own, one together with the database load.
- **Database load:** 1,000,000 `pgbench` rows in each of the five service databases, then 5 clients at 200 transactions per second for 45 seconds in all five at once.
- The columns are single samples, not averages.

## Repeat it on the 16 GB laptop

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
