# CAST source code delivery instructions

_Generated on 17 December 2026 · CAST delivery guide version 1.4.0_

| Technology | Route / platform | Options |
|---|---|---|
| Java / JEE | Maven | Web UI (JSP, JSF, HTML/JS), Database access (JDBC, JPA…), Services and messaging (REST, SOAP, JMS…), Spring Boot, Hibernate |
| TypeScript / modern JavaScript (Angular, React, Vue.js) |  |  |
| Mainframe (COBOL, JCL, CICS, IMS, PL/I, Assembler) | IBM z/OS | CICS, Db2 / SQL database, Scheduler (Control-M, TWS, $Universe…) |
| Databases / SQL (PL/SQL, T-SQL, Db2, etc.) |  | IBM Db2 for zOS, Oracle PLSQL |
| Shell scripts (sh, bash, ksh) |  |  |
| Message queues (JMS, IBM MQ, RabbitMQ, ActiveMQ, Kafka) |  |  |

## General principles

Reference: [Step 1 - Package the source code](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/)

- Get the code from the repository (Git, SVN...) at the branch or tag to analyze, without reorganizing folders; one top-level folder per repository. ([details](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#get-the-code-from-your-repository))
- Deliver everything needed to build: sources, build files (pom.xml, package.json, .csproj...), third-party libraries. Only Maven and NuGet can be resolved automatically. ([details](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#deliver-everything-needed-to-build-the-application))
- Add the code generated during the build (WSDL/XSD, annotation processors, Protocol Buffers) as source files, in a folder marked as generated. ([details](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#make-sure-the-code-is-complete))
- Leave out test code, generated documentation, large data files and compiled binaries (unless explicitly requested). ([details](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#what-to-leave-out))
- Relational databases: one complete DDL script per database/schema (tables, views, indexes, procedures, triggers), with no data. ([details](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#databases))
- Files in ASCII or a supported Unicode encoding. ([details](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#character-sets))
- A single ZIP (or source folder), one top-level folder per technology; zip the contents of the parent folder, not the folder itself. ([details](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#package-structure))

## Java / JEE

_Covered versions: Java: 1.1 - 1.4 and 5 - 25 ; Eclipse Project (Java): 3.x and more ; Java Server Pages: 1 - 2.3_

**What to deliver:**

- All .java files, including code generated during the build (JAXB, WSDL, gRPC, annotation processors)
- Configuration and framework files: XML, properties, JSON, YAML, mappings, web.xml, JSP, XSL, TLD, DTD, HTML, JS, CSS, WSDL, WSDD
- All POM files (including parents) and Gradle build files
- All JARs needed to build (JDK, JEE, third-party), unless resolved from a Maven repository; custom JARs delivered with their source code
- Ant/Ivy scripts, for information
- No .war, .ear, .class or data files
- Reference: https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#java-and-jee

**Delivery guide: [Maven](https://doc.castsoftware.com/technologies/jee/expected-input/maven/)**

- [Interview and collection workflow](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#consultant-interview-and-collection-workflow)
- [Maven build files](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#maven-build-files)
- [Java source](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#java-source)
- [JSP, JSF and web resources](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#jsp-jsf-and-web-resources)
- [XML and properties configuration](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#xml-and-properties-configuration)
- [Libraries and application server APIs](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#libraries-and-application-server-apis)
- [Databases and SQL](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#databases-and-sql)
- [Messaging and service contracts](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#messaging-and-service-contracts)
- [Package the delivery](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#5-package-the-delivery)
- [Check before handover](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#6-check-before-handover)
- [Keep the delivery current (next deliveries)](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#keep-delivery-current)
- [Delivery inventory](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#delivery-inventory-purpose)

**Documentation:**

- Delivery instructions: [JEE source delivery (Expected Input)](https://doc.castsoftware.com/technologies/jee/expected-input/)
- Overview: [JEE ecosystem](https://doc.castsoftware.com/technologies/jee/ecosystem/)
- Analysis configuration: [JEE analysis configuration](https://doc.castsoftware.com/technologies/jee/analysis-config/)
- Covered technologies: [JEE Covered Technologies](https://doc.castsoftware.com/technologies/jee/covered-technos/)

**Extensions for the ticked options:**

- Frameworks and application logic: [Spring Boot](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.jee/)
- Relational data access (ORM, drivers): [Hibernate](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.java.hibernate/)

## TypeScript / modern JavaScript (Angular, React, Vue.js)

_Covered versions: Javascript: 1 - 1.8.x to ECMA 6 ; TypeScript: 1.x - 5.x_

**What to deliver:**

- Pre-compilation source code, with project and configuration files
- Angular: .ts, .html, .css, .scss (exclude spec.ts)
- ReactJS: .js (exclude spec and test files)
- package.json and package-lock.json, without node_modules
- Reference: https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#web

**Documentation:**

- Delivery instructions: [TypeScript and Frameworks (Angular, React, Node.js, etc.)](https://doc.castsoftware.com/technologies/web/typescript/com.castsoftware.typescript/)
- Extension / analyzer: [React.js](https://doc.castsoftware.com/technologies/web/reactjs/com.castsoftware.reactjs/)
- Extension / analyzer: [Vue.js](https://doc.castsoftware.com/technologies/web/vuejs/com.castsoftware.vuejs/)
- Covered technologies: [Web Covered Technologies](https://doc.castsoftware.com/technologies/web/covered-technos/)

## Mainframe (COBOL, JCL, CICS, IMS, PL/I, Assembler)

**What to deliver:**

- Follow the detailed Mainframe expected input page: platform qualification, artifact types, extraction (PDS dump, CICS CSD), folder structure
- Reference: https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#ibm-mainframe

**More details (2022, section “IBM Mainframe zOS (Cobol, JCL, CICS)”):**

- Option 1: PDS export (IEBPTPCH, one PDS per source type), in ASCII with readable line ends, plus .CSD (CICS definitions, via DFHCSDUP) and .BMS
- Option 2: one file per object, one folder per application with COBOL, BATCH, TRANSACTION, IMS sub-folders
- Extensions: programs .cbl/.cob/.cobol; copybooks .cpy/.copy; IMS .psb/.dbd; CICS .csd/.bms; JCL .jcl, procedures .prc/.proc, includes .inc
- EGL: .egl, .egldd, .eglbld, .project files under one folder tree
- Reference: [Source Code Delivery Instructions (v2-7, March 2022, CAST AIP)](https://doc.castsoftware.com/export-v2/fbp/source-code-delivery-instructions/)

**Delivery guide: [IBM z/OS](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/)** (support extended)

- [Interview and collection workflow](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#consultant-interview-and-collection-workflow)
- [COBOL](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#cobol)
- [JCL / PROC](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#jcl--proc)
- [CICS](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#cics)
- [DB2 for z/OS](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#db2-for-zos)
- [MQ and messaging](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#mq-and-messaging)
- [Schedulers and transfers](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#schedulers-transfers-and-output-services)
- [Individual source files](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#individual-source-files)
- [Package the delivery](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#6-package-the-delivery)
- [Check before handover](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#7-check-the-delivery-before-handover)
- [Checklist by language](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#route-checklist-by-language-and-technology)
- [Keep the delivery current (next deliveries)](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#keep-delivery-current)
- [Delivery inventory](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#delivery-inventory-purpose)

**Documentation:**

- Delivery instructions: [Mainframe source delivery (Expected Input)](https://doc.castsoftware.com/technologies/mainframe/expected-input/)
- Overview: [Mainframe ecosystem (languages, transaction managers, databases, services)](https://doc.castsoftware.com/technologies/mainframe/ecosystem/)
- Analysis configuration: [Mainframe analysis configuration](https://doc.castsoftware.com/technologies/mainframe/analysis-config/)
- Covered technologies: [Mainframe Covered Technologies](https://doc.castsoftware.com/technologies/mainframe/covered-technos/)

## Databases / SQL (PL/SQL, T-SQL, Db2, etc.)

**What to deliver:**

- One complete DDL script per database/schema, with no data (see general principles)
- Reference: https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#sql-databases

**More details (2022, section “SQL — Database”):**

- One DDL script per database/schema with constraints, indexes, procedures, triggers; no incremental scripts and no data
- Oracle: extract with SYSTEM or a dedicated user with the required rights; SQL Server / Sybase: specific rights (see the rights page)
- Teradata: sample script based on BTEQ
- sqltablesize file if the XXL/XXS rules are enabled
- Reference: [Source Code Delivery Instructions (v2-7, March 2022, CAST AIP)](https://doc.castsoftware.com/export-v2/fbp/source-code-delivery-instructions/)

**Documentation:**

- Delivery instructions: [Prepare and deliver the source code (SQL)](https://doc.castsoftware.com/technologies/sql/prepare/)
- Detailed delivery guide: [Packaging, delivering and analyzing source code (SQL Analyzer, DDL extraction)](https://doc.castsoftware.com/technologies/sql/extensions/com.castsoftware.sqlanalyzer/additional-doc/packaging/)
- Prerequisites: [Rights required for extraction](https://doc.castsoftware.com/technologies/sql/prepare/rights/)
- Detailed delivery guide: [Database move](https://doc.castsoftware.com/technologies/sql/prepare/db-move/)
- Analysis configuration: [SQL analysis configuration](https://doc.castsoftware.com/technologies/sql/analysis-config/)
- Covered technologies: [SQL Covered Technologies](https://doc.castsoftware.com/technologies/sql/covered-technos/)

**Extensions for the ticked options:**

- [IBM Db2 for zOS](https://doc.castsoftware.com/technologies/sql/extensions/com.castsoftware.sql.movetocloud/)
- [Oracle PLSQL](https://doc.castsoftware.com/technologies/sql/extensions/com.castsoftware.sql.movetocloud/)

## Shell scripts (sh, bash, ksh)

**What to deliver:**

- Korn, Bourne, C shell: one artifact per file
- Reference: https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#shell-scripts

**Documentation:**

- Delivery instructions: [Shell Analyzer](https://doc.castsoftware.com/technologies/shell/com.castsoftware.shell/)
- Covered technologies: [Shell Covered Technologies](https://doc.castsoftware.com/technologies/shell/covered-technos/)

## Message queues (JMS, IBM MQ, RabbitMQ, ActiveMQ, Kafka)

**What to deliver:**

- All queue configuration files, with the application code that uses them
- Reference: https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#message-queues

**Documentation:**

- Extension / analyzer: [Message Queues for Java (JMS, IBM MQ, RabbitMQ, ActiveMQ, Kafka)](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.mqe/)

## No dedicated analyzer (check with CAST)

No dedicated CAST analyzer: deliver the source files as they are, in one top-level folder per technology, with the build or project files. Check with CAST before delivery what will be analyzed (for example with a generic analyzer) or only inventoried.

- Delphi / Pascal
