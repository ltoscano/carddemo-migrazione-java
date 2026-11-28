# Roadmap of `messaging`

Recommended execution order (dependencies from other contexts are listed in each issue):

1. `messaging/01` - Bootstrap the `messaging` module on the shared core - depends on: kernel/01 - file: [01-bootstrap-the-messaging-module-on-the-shared-core.md](issues/01-bootstrap-the-messaging-module-on-the-shared-core.md)
2. `messaging/02` - Golden fixtures for `messaging` (generated once from the COBOL) - depends on: messaging/01 - file: [02-golden-fixtures-for-messaging-generated-once-from-the-cobol.md](issues/02-golden-fixtures-for-messaging-generated-once-from-the-cobol.md)
3. `messaging/03` - Port `COACCT01` (MQ-triggered CICS program) - depends on: messaging/01, accounts/02, messaging/02 - file: [03-port-coacct01-mq-triggered-cics-program.md](issues/03-port-coacct01-mq-triggered-cics-program.md)
4. `messaging/04` - Port `CODATE01` (MQ-triggered CICS program) - depends on: messaging/01, messaging/02 - file: [04-port-codate01-mq-triggered-cics-program.md](issues/04-port-codate01-mq-triggered-cics-program.md)
5. `messaging/05` - Spring JMS + ActiveMQ Artemis + PostgreSQL in Docker Compose for `messaging` - depends on: messaging/01 - file: [05-spring-jms-activemq-artemis-postgresql-in-docker-compose-for.md](issues/05-spring-jms-activemq-artemis-postgresql-in-docker-compose-for.md)
6. `messaging/06` - Atomic queue PUT + PostgreSQL UPDATE: JTA/XA vs outbox test for `messaging` - depends on: messaging/05, messaging/03, messaging/04 - file: [06-atomic-queue-put-postgresql-update-jta-xa-vs-outbox-test-for.md](issues/06-atomic-queue-put-postgresql-update-jta-xa-vs-outbox-test-for.md)
7. `messaging/07` - Publish and verify the minimal contract of `messaging` (API + events) - depends on: messaging/03, messaging/04 - file: [07-publish-and-verify-the-minimal-contract-of-messaging-api-eve.md](issues/07-publish-and-verify-the-minimal-contract-of-messaging-api-eve.md)
8. `messaging/08` - Characterization test suite for `messaging` (layer 1: isolated unit tests) - depends on: messaging/03, messaging/04, messaging/02 - file: [08-characterization-test-suite-for-messaging-layer-1-isolated-u.md](issues/08-characterization-test-suite-for-messaging-layer-1-isolated-u.md)
9. `messaging/09` - Golden MQ messages for `messaging` (pending-golden) - depends on: messaging/01 - file: [09-golden-mq-messages-for-messaging-pending-golden.md](issues/09-golden-mq-messages-for-messaging-pending-golden.md)
