# Instructions de livraison CAST

**Produit :** CAST Imaging (V3)

_Généré le 17 décembre 2026 · Guide de livraison CAST version 1.6.0_

| Technologie | Route / plateforme | Options |
|---|---|---|
| Java / JEE | Maven | Interface web (JSP, JSF, HTML/JS), Accès base de données (JDBC, JPA…), Services et messaging (REST, SOAP, JMS…), Spring Boot, Hibernate |
| TypeScript / JavaScript moderne (Angular, React, Vue.js) |  |  |
| Mainframe (COBOL, JCL, CICS, IMS, PL/I, Assembler) | IBM z/OS | CICS, Db2 / base SQL, Ordonnanceur (Control-M, TWS, $Universe…) |
| Bases de données / SQL (PL/SQL, T-SQL, DB2, etc.) |  | IBM Db2 for zOS, Oracle PLSQL |
| Scripts Shell (sh, bash, ksh) |  |  |
| Files de messages (JMS, IBM MQ, RabbitMQ, ActiveMQ, Kafka) |  |  |

## Principes généraux

Référence : [Step 1 - Package the source code](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/)

- Extraire le code depuis le référentiel (Git, SVN...), à la branche/au tag analysé, sans réorganiser l'arborescence ; un dossier de premier niveau par référentiel. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#get-the-code-from-your-repository))
- Livrer tout ce qu'il faut pour compiler : sources, fichiers de build (pom.xml, package.json, .csproj...), bibliothèques tierces. Seuls Maven et NuGet peuvent être résolus automatiquement. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#deliver-everything-needed-to-build-the-application))
- Ajouter le code généré au build (WSDL/XSD, annotation processors, Protocol Buffers) sous forme de sources, dans un dossier identifié comme généré. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#make-sure-the-code-is-complete))
- Exclure le code de test, la doc générée, les gros fichiers de données et les binaires compilés (sauf demande explicite). ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#what-to-leave-out))
- Bases relationnelles : un script DDL complet par base/schéma (tables, vues, index, procédures, triggers), sans données. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#databases))
- Fichiers en ASCII ou dans un encodage Unicode supporté. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#character-sets))
- Un seul ZIP (ou dossier source), un dossier de premier niveau par technologie ; zipper le contenu du dossier parent, pas le dossier lui-même. ([détail](https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#package-structure))

## Questions générales à poser au client

- Quel est le périmètre exact de l'application : modules, référentiels, branches ou tags à analyser ?
- Où est le code source (Git, SVN, TFS, mainframe…) et qui peut l'extraire ?
- Quelle version est livrée (branche ou tag, date de gel) ?
- Y a-t-il du code généré, des bibliothèques maison ou du code tiers à inclure ou à exclure ?
- Quelles bases de données et quels schémas l'application utilise-t-elle ?
- Quelles applications ou quels systèmes externes l'application appelle-t-elle, ou par lesquels est-elle appelée ?
- Qui est le contact technique côté client pendant l'analyse ?

## Java / JEE

_Versions couvertes : Java : 1.1 - 1.4 and 5 - 25 ; Eclipse Project (Java) : 3.x and more ; Java Server Pages : 1 - 2.3_

**Sélection :** Maven · Interface web (JSP, JSF, HTML/JS) · Accès base de données (JDBC, JPA…) · Services et messaging (REST, SOAP, JMS…) · Spring Boot · Hibernate

**À livrer :**

- Tous les .java, y compris le code généré au build (JAXB, WSDL, gRPC, annotation processors)
- Fichiers de config et framework : XML, properties, JSON, YAML, mappings, web.xml, JSP, XSL, TLD, DTD, HTML, JS, CSS, WSDL, WSDD
- Tous les POM (y compris parents) et fichiers Gradle
- Tous les JAR nécessaires au build (JDK, JEE, tiers), sauf s'ils sont résolus depuis un dépôt Maven ; JAR maison livrés avec leurs sources
- Scripts Ant/Ivy pour information
- Pas de .war, .ear, .class ni fichiers de données
- Référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#java-and-jee

**Guide de livraison : [Maven](https://doc.castsoftware.com/technologies/jee/expected-input/maven/)**

- [Entretien et workflow de collecte](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#consultant-interview-and-collection-workflow)
- [Maven build files](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#maven-build-files)
- [Java source](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#java-source)
- [JSP, JSF and web resources](https://doc.castsoftware.com/technologies/jee/expected-input/maven/#jsp-jsf-and-web-resources)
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

**Extensions des options cochées :**

- Frameworks et logique applicative : [Spring Boot](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.jee/)
- Accès aux bases relationnelles (ORM, drivers) : [Hibernate](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.java.hibernate/)

**Questions à poser au client :**

- Quel outil de build : Maven, Gradle, Ant ou aucun ? Quelle version du JDK ?
- Les dépendances viennent-elles d'un dépôt Maven accessible (Nexus, Artifactory) ou faut-il livrer les JAR ?
- Quels frameworks : Spring, Hibernate/JPA, EJB, Struts, JSF… ?
- Quel serveur d'application (Tomcat, WebSphere, WebLogic, JBoss) et quelles API spécifiques ?
- Y a-t-il du code généré au build (WSDL, JAXB, gRPC, annotation processors) ?

## TypeScript / JavaScript moderne (Angular, React, Vue.js)

_Versions couvertes : Javascript : 1 - 1.8.x to ECMA 6 ; TypeScript : 1.x - 5.x_

**À livrer :**

- Code source avant compilation, avec fichiers de projet et de configuration
- Angular : .ts, .html, .css, .scss (exclure les spec.ts)
- ReactJS : .js (exclure spec et tests)
- package.json et package-lock.json, sans node_modules
- Référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#web

**Documentation :**

- Instructions de livraison : [TypeScript and Frameworks (Angular, React, Node.js, etc.)](https://doc.castsoftware.com/technologies/web/typescript/com.castsoftware.typescript/)
- Extension / analyseur : [React.js](https://doc.castsoftware.com/technologies/web/reactjs/com.castsoftware.reactjs/)
- Extension / analyseur : [Vue.js](https://doc.castsoftware.com/technologies/web/vuejs/com.castsoftware.vuejs/)
- Technologies couvertes : [Web Covered Technologies](https://doc.castsoftware.com/technologies/web/covered-technos/)

**Questions à poser au client :**

- Quel framework : Angular, React, Vue.js ? Quelles versions ?
- Le package.json et le fichier de verrouillage (package-lock, yarn.lock) sont-ils fournis ?
- Y a-t-il du code généré (clients d'API, OpenAPI) à inclure ?

## Mainframe (COBOL, JCL, CICS, IMS, PL/I, Assembler)

**Sélection :** IBM z/OS · CICS · Db2 / base SQL · Ordonnanceur (Control-M, TWS, $Universe…)

**À livrer :**

- Suivre la page détaillée Mainframe expected input : qualification de la plateforme, types d'artefacts, extraction (PDS dump, CSD CICS), structure de dossiers
- Référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#ibm-mainframe

**Guide de livraison : [IBM z/OS](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/)** (support étendu)

- [Entretien et workflow de collecte](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#consultant-interview-and-collection-workflow)
- [COBOL](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#cobol)
- [JCL / PROC](https://doc.castsoftware.com/technologies/mainframe/expected-input/zos/#jcl--proc)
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

**Questions à poser au client :**

- Quelle plateforme : z/OS (IBM) ou COBOL distribué (Micro Focus, ACUCOBOL…) ?
- Quels types de membres : COBOL, copybooks, JCL, PROC, PL/I, Assembler, maps BMS/MFS ?
- Moniteurs et données : CICS, IMS, Db2, VSAM, IDMS ?
- Livraison par PDS dump ou par fichiers extraits, et dans quel encodage ?
- Quel ordonnanceur (Control-M, TWS, $Universe) et peut-on en exporter les définitions ?

## Bases de données / SQL (PL/SQL, T-SQL, DB2, etc.)

**Sélection :** IBM Db2 for zOS · Oracle PLSQL

**À livrer :**

- Un script DDL par base/schéma, complet et sans données (cf. principes généraux)
- Référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#sql-databases

**Documentation :**

- Instructions de livraison : [Prepare and deliver the source code (SQL)](https://doc.castsoftware.com/technologies/sql/prepare/)
- Guide de livraison détaillé : [Packaging, delivering and analyzing source code (SQL Analyzer, extraction DDL)](https://doc.castsoftware.com/technologies/sql/extensions/com.castsoftware.sqlanalyzer/additional-doc/packaging/)
- Prérequis : [Droits nécessaires pour l'extraction](https://doc.castsoftware.com/technologies/sql/prepare/rights/)
- Guide de livraison détaillé : [Migration de base (DB move)](https://doc.castsoftware.com/technologies/sql/prepare/db-move/)
- Configuration d'analyse : [Configuration d'analyse SQL](https://doc.castsoftware.com/technologies/sql/analysis-config/)
- Technologies couvertes : [SQL Covered Technologies](https://doc.castsoftware.com/technologies/sql/covered-technos/)

**Extensions des options cochées :**

- [IBM Db2 for zOS](https://doc.castsoftware.com/technologies/sql/extensions/com.castsoftware.sql.movetocloud/)
- [Oracle PLSQL](https://doc.castsoftware.com/technologies/sql/extensions/com.castsoftware.sql.movetocloud/)

**Questions à poser au client :**

- Quels SGBD et quelles versions (Oracle, SQL Server, Db2, PostgreSQL…) ?
- Peut-on extraire un DDL complet par schéma (tables, vues, procédures, triggers), sans données ?
- Quels schémas appartiennent à l'application et lesquels sont partagés ?

## Scripts Shell (sh, bash, ksh)

**À livrer :**

- Korn, Bourne, C shell : un artefact par fichier
- Référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#shell-scripts

**Documentation :**

- Instructions de livraison : [Shell Analyzer](https://doc.castsoftware.com/technologies/shell/com.castsoftware.shell/)
- Technologies couvertes : [Shell Covered Technologies](https://doc.castsoftware.com/technologies/shell/covered-technos/)

**Questions à poser au client :**

- Quels interpréteurs (sh, bash, ksh, PowerShell, .bat) et où sont les scripts déployés ?
- Les scripts appellent-ils des programmes, des bases ou des transferts de fichiers à prendre en compte ?

## Files de messages (JMS, IBM MQ, RabbitMQ, ActiveMQ, Kafka)

**À livrer :**

- Tous les fichiers de configuration des files, avec le code applicatif qui les utilise
- Référence : https://doc.castsoftware.com/imaging/onboard/packaging-instructions/#message-queues

**Documentation :**

- Extension / analyseur : [Message Queues pour Java (JMS, IBM MQ, RabbitMQ, ActiveMQ, Kafka)](https://doc.castsoftware.com/technologies/jee/extensions/com.castsoftware.mqe/)

**Questions à poser au client :**

- Quels middlewares (IBM MQ, RabbitMQ, Kafka, JMS) et quels noms de files ou topics ?
- Les noms de files sont-ils dans le code ou dans des fichiers de configuration ?

## Sans analyseur dédié (à valider avec CAST)

Pas d'analyseur CAST dédié : livrer les sources telles quelles, dans un dossier de premier niveau par technologie, avec les fichiers de build ou de projet. Valider avec CAST avant la livraison ce qui sera analysé (par exemple avec un analyseur générique) ou seulement inventorié.

- Delphi / Pascal
