# Instructions de livraison CAST

Sources analysées : spec-exemple.txt

## Technologies détectées

| Technologie | Famille | Indices trouvés |
|---|---|---|
| Java / JEE | Langages objet | java, maven, pom.xml, spring |
| Mainframe (COBOL, JCL, CICS, IMS, PL/I, Assembler) | Mainframe & Midrange | cics, cobol, jcl, z/os |
| Bases de données / SQL (PL/SQL, T-SQL, DB2, etc.) | Données | db2, oracle 19c, pl/sql, procédures stockées, sql |
| TypeScript, Angular, React, Vue.js | Web | angular, angular 15, npm, typescript |
| Scripts Shell (sh, bash, ksh) | Langages de script | ksh |
| Files de messages (JMS, IBM MQ, RabbitMQ, ActiveMQ, Kafka) | Intégration | ibm mq |

## Principes généraux (toutes technologies)

Référence : [Step 1 - Package the source code](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/)

- Extraire le code depuis le référentiel (Git, SVN...), à la branche/au tag analysé, sans réorganiser l'arborescence ; un dossier de premier niveau par référentiel. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#get-the-code-from-your-repository))
- Livrer tout ce qu'il faut pour compiler : sources, fichiers de build (pom.xml, package.json, .csproj...), bibliothèques tierces. Seuls Maven et NuGet peuvent être résolus automatiquement. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#deliver-everything-needed-to-build-the-application))
- Ajouter le code généré au build (WSDL/XSD, annotation processors, Protocol Buffers) sous forme de sources, dans un dossier identifié comme généré. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#make-sure-the-code-is-complete))
- Exclure le code de test, la doc générée, les gros fichiers de données et les binaires compilés (sauf demande explicite). ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#what-to-leave-out))
- Bases relationnelles : un script DDL complet par base/schéma (tables, vues, index, procédures, triggers), sans données. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#databases))
- Fichiers en ASCII ou dans un encodage Unicode supporté. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#character-sets))
- Un seul ZIP (ou dossier source), un dossier de premier niveau par technologie ; zipper le contenu du dossier parent, pas le dossier lui-même. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#package-structure))

## Java / JEE

**À livrer (packaging) :**

- Tous les .java, y compris le code généré au build (JAXB, WSDL, gRPC, annotation processors)
- Fichiers de config et framework : XML, properties, JSON, YAML, mappings, web.xml, JSP, XSL, TLD, DTD, HTML, JS, CSS, WSDL, WSDD
- Tous les POM (y compris parents) et fichiers Gradle
- Tous les JAR nécessaires au build (JDK, JEE, tiers), sauf s'ils sont résolus depuis un dépôt Maven ; JAR maison livrés avec leurs sources
- Scripts Ant/Ivy pour information
- Pas de .war, .ear, .class ni fichiers de données
- Section de référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#java-and-jee

**Guide de livraison : [Maven](https://doc.castsoftware.com/technologies/jee/expected-input/maven/)**

- [Entretien et workflow de collecte](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#consultant-interview-and-collection-workflow)
- [Maven build files](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#maven-build-files)
- [Java source](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#java-source)
- [XML and properties configuration](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#xml-and-properties-configuration)
- [Libraries and application server APIs](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#libraries-and-application-server-apis)
- [Databases and SQL](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#databases-and-sql)
- [Messaging and service contracts](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#messaging-and-service-contracts)
- [Package the delivery](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#5-package-the-delivery)
- [Check before handover](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#6-check-before-handover)
- [Maintenir la livraison à jour (livraisons suivantes)](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#keep-delivery-current)
- [Inventaire de livraison](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#delivery-inventory-purpose)

**Documentation :**

- Instructions de livraison : [JEE source delivery (Expected Input)](https://doc.castsoftware.com/technologies/jee/expected-input/)
- Vue d'ensemble : [Écosystème JEE](https://doc.castsoftware.com/technologies/jee/ecosystem/)
- Configuration d'analyse : [Configuration d'analyse JEE](https://doc.castsoftware.com/technologies/jee/analysis-config/)
- Technologies couvertes : [JEE Covered Technologies](https://doc.castsoftware.com/technologies/jee/covered-technos/)

**Frameworks détectés :**

- [Spring MVC / Spring Boot](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.springmvc/) (spring boot)
- [Spring Data](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.springdata/) (jpa)
- [Hibernate](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.java.hibernate/) (hibernate)
- [JAX-RS (REST)](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.jaxrs/) (jax-rs)
- [JMS / Kafka / RabbitMQ (Java)](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.mqe/) (ibm mq)

## Mainframe (COBOL, JCL, CICS, IMS, PL/I, Assembler)

**À livrer (packaging) :**

- Suivre la page détaillée Mainframe expected input : qualification de la plateforme, types d'artefacts, extraction (PDS dump, CSD CICS), structure de dossiers
- Section de référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#ibm-mainframe

**Compléments (document 2022, section « IBM Mainframe zOS (Cobol, JCL, CICS) ») :**

- Option 1 : export des PDS (IEBPTPCH, un PDS par type de source), en ASCII avec fins de ligne lisibles, plus .CSD (définitions CICS, via DFHCSDUP) et .BMS
- Option 2 : un fichier par objet, un dossier par application avec sous-dossiers COBOL, BATCH, TRANSACTION, IMS
- Extensions : programmes .cbl/.cob/.cobol ; copybooks .cpy/.copy ; IMS .psb/.dbd ; CICS .csd/.bms ; JCL .jcl, procédures .prc/.proc, includes .inc
- EGL : fichiers .egl, .egldd, .eglbld, .project sous une même arborescence
- Référence : [Source Code Delivery Instructions (v2-7, mars 2022, CAST AIP)](https://doc.castsoftware.com/export-v2/fbp/source-code-delivery-instructions/)

**Guide de livraison : [IBM z/OS](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/)** (support étendu)

- [Entretien et workflow de collecte](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#consultant-interview-and-collection-workflow)
- [COBOL](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#cobol)
- [JCL / PROC](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#jcl--proc)
- [Scripts shell, batch, PowerShell](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#shell-batch-powershell-and-other-scripts)
- [CICS](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#cics)
- [DB2 for z/OS](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#db2-for-zos)
- [MQ et messaging](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#mq-and-messaging)
- [Ordonnanceurs et transferts](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#schedulers-transfers-and-output-services)
- [Fichiers sources individuels](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#individual-source-files)
- [Package the delivery](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#6-package-the-delivery)
- [Check before handover](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#7-check-the-delivery-before-handover)
- [Checklist par langage](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#route-checklist-by-language-and-technology)
- [Maintenir la livraison à jour (livraisons suivantes)](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#keep-delivery-current)
- [Inventaire de livraison](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#delivery-inventory-purpose)

**Documentation :**

- Instructions de livraison : [Mainframe source delivery (Expected Input)](https://doc.castsoftware.com/technologies/mainframe/expected-input/)
- Vue d'ensemble : [Écosystème Mainframe (langages, moniteurs, bases, services)](https://doc.castsoftware.com/technologies/mainframe/ecosystem/)
- Configuration d'analyse : [Configuration d'analyse Mainframe](https://doc.castsoftware.com/technologies/mainframe/analysis-config/)
- Technologies couvertes : [Mainframe Covered Technologies](https://doc.castsoftware.com/technologies/mainframe/covered-technos/)

## Bases de données / SQL (PL/SQL, T-SQL, DB2, etc.)

**À livrer (packaging) :**

- Un script DDL par base/schéma, complet et sans données (cf. principes généraux)
- Section de référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#sql-databases

**Compléments (document 2022, section « SQL — Database ») :**

- Un script DDL par base/schéma avec contraintes, index, procédures, triggers ; sans scripts incrémentaux ni données
- Oracle : extraction avec SYSTEM ou un utilisateur dédié ayant les droits requis ; SQL Server / Sybase : droits spécifiques (voir page des droits)
- Teradata : script d'exemple basé sur BTEQ
- Fichier sqltablesize si les règles XXL/XXS sont activées
- Référence : [Source Code Delivery Instructions (v2-7, mars 2022, CAST AIP)](https://doc.castsoftware.com/export-v2/fbp/source-code-delivery-instructions/)

**Documentation :**

- Instructions de livraison : [Prepare and deliver the source code (SQL)](https://doc.castsoftware.com/technologies/sql/prepare/)
- Guide de livraison détaillé : [Packaging, delivering and analyzing source code (SQL Analyzer, extraction DDL)](https://doc.castsoftware.com/technologies/sql/extensions/com.castsoftware.sqlanalyzer/additional-doc/packaging/)
- Prérequis : [Droits nécessaires pour l'extraction](https://doc.castsoftware.com/technologies/sql/prepare/rights/)
- Guide de livraison détaillé : [Migration de base (DB move)](https://doc.castsoftware.com/technologies/sql/prepare/db-move/)
- Configuration d'analyse : [Configuration d'analyse SQL](https://doc.castsoftware.com/technologies/sql/analysis-config/)
- Technologies couvertes : [SQL Covered Technologies](https://doc.castsoftware.com/technologies/sql/covered-technos/)

## TypeScript, Angular, React, Vue.js

**À livrer (packaging) :**

- Code source avant compilation, avec fichiers de projet et de configuration
- Angular : .ts, .html, .css, .scss (exclure les spec.ts)
- ReactJS : .js (exclure spec et tests)
- package.json et package-lock.json, sans node_modules
- Section de référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#web

**Documentation :**

- Instructions de livraison : [TypeScript and Frameworks (Angular, React, Node.js, etc.)](https://doc.castsoftware.com/technologies/web/typescript/com.castsoftware.typescript/)
- Extension / analyseur : [React.js](https://doc.castsoftware.com/technologies/web/reactjs/com.castsoftware.reactjs/)
- Extension / analyseur : [Vue.js](https://doc.castsoftware.com/technologies/web/vuejs/com.castsoftware.vuejs/)
- Technologies couvertes : [Web Covered Technologies](https://doc.castsoftware.com/technologies/web/covered-technos/)

## Scripts Shell (sh, bash, ksh)

**À livrer (packaging) :**

- Korn, Bourne, C shell : un artefact par fichier
- Section de référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#shell-scripts

**Documentation :**

- Instructions de livraison : [Shell Analyzer](https://doc.castsoftware.com/technologies/shell/com.castsoftware.shell/)
- Technologies couvertes : [Shell Covered Technologies](https://doc.castsoftware.com/technologies/shell/covered-technos/)

## Files de messages (JMS, IBM MQ, RabbitMQ, ActiveMQ, Kafka)

**À livrer (packaging) :**

- Tous les fichiers de configuration des files, avec le code applicatif qui les utilise
- Section de référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#message-queues

**Documentation :**

- Extension / analyseur : [Message Queues pour Java (JMS, IBM MQ, RabbitMQ, ActiveMQ, Kafka)](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.mqe/)

## Technologies sans analyseur dédié (à valider avec CAST)

- Delphi / Pascal (delphi)
