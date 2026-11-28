# Schema `deps.json` (output of `legacyscan scan`)

All paths are relative to the root of the analysed repo; line numbers are physical (1-based) in the source file.

| Key | Type | Content |
|---|---|---|
| `config_name`, `commit` | str | name from the config; `git rev-parse HEAD` of the repo (empty if it is not a git repo) |
| `scope_modules` | [str] | ids of the modules with `in_scope: true` |
| `programs` | {NAME: obj} | one object per COBOL program (see below) |
| `copybooks` | {NAME: {path, records:[str], fields:[field]}} | `field` = `{level,name,pic,usage,redefines,occurs,value,line}` |
| `copybook_users` | {COPYBOOK: [program]} | who includes the copybook (COPY/INCLUDE) |
| `record_to_copybook` | {RECORD-01: COPYBOOK} | level 01 -> copybook that defines it |
| `xctl`, `link`, `start`, `return_transid` | {program: [target]} | CICS control transfers; unresolved targets start with `?` |
| `cics_file_rw`, `cics_file_rw_lines` | {FILE: {program: [verb]}} / line numbers | EXEC CICS file accesses |
| `bms_maps` | {map: path} | screen maps |
| `csd_files`, `csd_transactions`, `csd_programs`, `csd_tdqueues` | | transaction-monitor resource definitions; `csd_transactions[TRANS] = {program, description, module}` |
| `jcl` | {JOB: {job,module,path,steps:[{step,pgm,proc,parm,dds:[{dd,dsn,disp}]}],idcams_defs:[{kind,name,keys,recordsize,relate}]}} | procs are keyed with the suffix `jcl.proc_suffix` |
| `scheduler_jobs` | {JOB: {folder, in:[cond], out:[cond]}} | entry/exit conditions (batch chains) |
| `inventory` | {module:type: [file]} | counts per type |

## `programs[NOME]`
`path, module, program_id, loc, is_cics, copies[], copies_line{}, calls[], calls_line{}, calls_dynamic[], selects[{file,ddname,org,access,record_key,alt_key,line}],
fd_records, file_recs, file_io{file:{VERB|open:MODE: line}}, cics[{verb,line,...}], sql[], sql_stmts[], dli[], mq[] (MQ API names called),
mq_facts{api_calls,options,queue_literals,syncpoint,trigger_retrieve,wait_interval}, layouts{01: [field]} (only 01 levels matching `cobol.layout_regex`), submits_proc[], submits_line{}`.
