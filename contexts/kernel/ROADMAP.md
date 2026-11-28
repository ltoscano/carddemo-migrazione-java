# Roadmap of `kernel`

Recommended execution order (dependencies from other contexts are listed in each issue):

1. `kernel/01` - Shared core library: COBOL codecs, COMMAREA session model, shared texts - depends on: none - file: [01-shared-core-library-cobol-codecs-commarea-session-model-shar.md](issues/01-shared-core-library-cobol-codecs-commarea-session-model-shar.md)
2. `kernel/02` - Port `COBSWAIT` - UTILITY PROGRAM TO WAIT - depends on: kernel/01, kernel/06 - file: [02-port-cobswait-utility-program-to-wait.md](issues/02-port-cobswait-utility-program-to-wait.md)
3. `kernel/03` - Port `CSUTLDTC` (batch program) - depends on: kernel/01 - file: [03-port-csutldtc-batch-program.md](issues/03-port-csutldtc-batch-program.md)
4. `kernel/04` - Publish and verify the minimal contract of `kernel` (API + events) - depends on: kernel/02, kernel/03 - file: [04-publish-and-verify-the-minimal-contract-of-kernel-api-events.md](issues/04-publish-and-verify-the-minimal-contract-of-kernel-api-events.md)
5. `kernel/05` - Characterization test suite for `kernel` (layer 1: isolated unit tests) - depends on: kernel/02, kernel/03 - file: [05-characterization-test-suite-for-kernel-layer-1-isolated-unit.md](issues/05-characterization-test-suite-for-kernel-layer-1-isolated-unit.md)
6. `kernel/06` - Golden fixture for batch program `COBSWAIT` (blocked) - depends on: none - file: [06-golden-fixture-for-batch-program-cobswait-blocked.md](issues/06-golden-fixture-for-batch-program-cobswait-blocked.md)
7. `kernel/07` - JCL job `CBADMCDJ` as a Spring Batch job - depends on: none - file: [07-jcl-job-cbadmcdj-as-a-spring-batch-job.md](issues/07-jcl-job-cbadmcdj-as-a-spring-batch-job.md)
8. `kernel/08` - JCL job `CLOSEFIL` as a Spring Batch job - depends on: none - file: [08-jcl-job-closefil-as-a-spring-batch-job.md](issues/08-jcl-job-closefil-as-a-spring-batch-job.md)
9. `kernel/09` - JCL job `DALYREJS` as a Spring Batch job - depends on: none - file: [09-jcl-job-dalyrejs-as-a-spring-batch-job.md](issues/09-jcl-job-dalyrejs-as-a-spring-batch-job.md)
10. `kernel/10` - JCL job `DEFCUST` as a Spring Batch job - depends on: none - file: [10-jcl-job-defcust-as-a-spring-batch-job.md](issues/10-jcl-job-defcust-as-a-spring-batch-job.md)
11. `kernel/11` - JCL job `DEFGDGB` as a Spring Batch job - depends on: none - file: [11-jcl-job-defgdgb-as-a-spring-batch-job.md](issues/11-jcl-job-defgdgb-as-a-spring-batch-job.md)
12. `kernel/12` - JCL job `FTPJCL` as a Spring Batch job - depends on: none - file: [12-jcl-job-ftpjcl-as-a-spring-batch-job.md](issues/12-jcl-job-ftpjcl-as-a-spring-batch-job.md)
13. `kernel/13` - JCL job `INTRDRJ1` as a Spring Batch job - depends on: none - file: [13-jcl-job-intrdrj1-as-a-spring-batch-job.md](issues/13-jcl-job-intrdrj1-as-a-spring-batch-job.md)
14. `kernel/14` - JCL job `INTRDRJ2` as a Spring Batch job - depends on: none - file: [14-jcl-job-intrdrj2-as-a-spring-batch-job.md](issues/14-jcl-job-intrdrj2-as-a-spring-batch-job.md)
15. `kernel/15` - JCL job `OPENFIL` as a Spring Batch job - depends on: none - file: [15-jcl-job-openfil-as-a-spring-batch-job.md](issues/15-jcl-job-openfil-as-a-spring-batch-job.md)
16. `kernel/16` - JCL job `REPROC(proc)` as a Spring Batch job - depends on: none - file: [16-jcl-job-reproc-proc-as-a-spring-batch-job.md](issues/16-jcl-job-reproc-proc-as-a-spring-batch-job.md)
17. `kernel/17` - JCL job `REPTFILE` as a Spring Batch job - depends on: none - file: [17-jcl-job-reptfile-as-a-spring-batch-job.md](issues/17-jcl-job-reptfile-as-a-spring-batch-job.md)
18. `kernel/18` - JCL job `TXT2PDF1` as a Spring Batch job - depends on: none - file: [18-jcl-job-txt2pdf1-as-a-spring-batch-job.md](issues/18-jcl-job-txt2pdf1-as-a-spring-batch-job.md)
19. `kernel/19` - JCL job `WAITSTEP` as a Spring Batch job - depends on: kernel/02, kernel/06 - file: [19-jcl-job-waitstep-as-a-spring-batch-job.md](issues/19-jcl-job-waitstep-as-a-spring-batch-job.md)
