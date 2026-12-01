# **Sistemi di Trascrizione Audio e Diarizzazione Locale a Basso Costo**

Analisi tecnica e architetturale per contesti multi-speaker, privacy-first e ambienti offline.

# **1\. Obiettivo e Contesto Applicativo**

Il presente documento definisce le linee guida per la progettazione e l'implementazione di sistemi di trascrizione automatica e diarizzazione (identificazione degli interlocutori) a basso costo, ottimizzati per contesti caratterizzati dalla presenza di più relatori o interlocutori (es. dibattiti pubblici, conferenze, sale consiliari, meeting aziendali o studi professionali).

L'obiettivo primario è garantire un'elevata accuratezza del testo prodotto mantenendo il completo controllo dei dati audio e testuali. Ciò permette di:

* **Tutelare la privacy e la riservatezza**: operare in modalità totalmente locale (on-premise / edge), evitando l'invio di flussi audio sensibili verso infrastrutture cloud terze.  
* **Abattere i costi operativi**: eliminare i canoni di abbonamento ricorrenti legati ai servizi SaaS di trascrizione basati su consumo al minuto.  
* **Garantire continuità operativa**: assicurare il funzionamento del sistema anche in assenza di connettività di rete o in ambienti con coperture instabili.

# **2\. Analisi dei Limiti degli Strumenti Attuali**

L'analisi dei workflow tradizionali ed emergenti evidenzia precise limitazioni tecniche quando applicati a contesti multi-interlocutore professionali.

## **Assistenti su App di Messaggistica**

* **Assenza di Real-Time**: Non supportano l'ascolto continuo da microfono in tempo reale, operando esclusivamente in post-elaborazione su file di nota vocale già registrati e inviati.  
* **Separazione delle Voci Inadeguata**: Risultano inefficaci nei contesti con sovrapposizioni vocali o acustica ambientale complessa, non essendo progettati per la diarizzazione strutturata.

## **Soluzioni Cloud Aziendali Standard**

* **Dipendenza dalla Rete**: Subiscono interruzioni operative in caso di Down dei servizi cloud o degrado della larghezza di banda locale.  
* **Conformità e Riservatezza**: Spesso sollevano criticità relative al trattamento dei dati riservati, richiedendo complesse configurazioni enterprise e accordi contrattuali specifici per evitare il riutilizzo dei dati per l'addestramento dei modelli.

## **Registratori Vocali Nativi su Smartphone (AI Integrata)**

* **Elaborazione in Differita**: Molti modelli eseguono la trascrizione avanzata e la diarizzazione solo al termine della registrazione, non offrendo un vero flusso di lavoro real-time.  
* **Limiti Operativi**: Presentano vincoli sulla durata massima del singolo file registrato e richiedono frequentemente l'impostazione manuale preventiva della lingua parlata.  
* **Diarizzazione Limitata**: Mostrano tassi di errore elevati (Diarization Error Rate) quando il numero di speaker supera le 2-3 persone o in presenza di voci con timbri simili e microfoni ambientali non omnidirezionali.

# **3\. Architettura Multi-Microfono e Sincronizzazione (Post-Produzione / Offline)**

Per sessioni di registrazione complesse in cui non è strettamente necessaria la trascrizione istantanea, l'approccio post-elaborazione garantisce la massima accuratezza qualitativa.

## **Acquisizione Distribuita**

* Impiego di molteplici dispositivi di registrazione economici (es. smartphone dedicati, registratori portatili o PC) disposti strategicamente nello spazio (es. due ai lati del tavolo/palco e uno centrale).  
* Tutti i dispositivi vengono impostati rigorosamente in **Modalità Aereo** per azzerare il rischio di interruzioni (chiamate, notifiche) e limitare il consumo energetico.

## **Allineamento delle Timeline**

* Le tracce audio estratte dai singoli dispositivi vengono sincronizzate automaticamente tramite tecniche di **cross-correlazione dei picchi sonori**.  
* Tale processo elimina la necessità di generare o gestire timecode hardware dedicati durante l'evento, replicando la logica integrata nei software di montaggio e post-produzione audio/video.

## **Mix Intelligente e Pulizia Vocale**

* **Selezione Dinamica della Traccia**: Algoritmi di isolamento analizzano le tracce secondo per secondo, attivando e miscelando prioritariamente la sorgente che presenta il miglior rapporto segnale/rumore (SNR).  
* **Filtro Passa-Banda**: Applicazione di filtri spettrali per isolare il range delle frequenze vocali (80 Hz \- 8 kHz), abbattendo le frequenze estranee (brusii di fondo, condizionatori, ronzii elettrici).  
* **Pre-Elaborazione Open-Source**: Utilizzo di pipeline di denoising e dereverberazione per neutralizzare l'effetto eco tipico delle sale ampie o poco insonorizzate.

## **Diarizzazione e Trascrizione**

* **Stack Software**: Integrazione di modelli open-weight avanzati per il riconoscimento vocale e la separazione dei parlanti.  
* **Prestazioni e Funzionalità**: Capaci di gestire fino a 8 o più speaker distinti su file audio estesi, con supporto a prompt personalizzati per definire la formattazione di output (es. trascrizione verbatim, rimozione delle intercalari, inserimento dei timestamp o sintesi per punti).  
* **Efficienza Energetica**: Un'ora di audio multi-traccia viene elaborata e convertita in testo strutturato in circa 5-15 minuti su hardware consumer standard dotato di accelerazione GPU.

# **4\. Architettura Locale Real-Time / Edge AI a Basso Costo**

Nelle applicazioni che richiedono risposte immediate o sottotitolazione live in ambienti protetti (es. settore sanitario, udienze, consigli d'amministrazione), si adotta una pipeline locale a due stadi eseguibile su hardware contenuto (es. laptop con GPU da 4 GB VRAM o dispositivi Edge AI).

## **Stadio 1: Speech-to-Text (STT) \+ Diarizzazione Streaming**

* Il flusso audio in ingresso dal microfono viene segmentato in tempo reale da un modello Speech-to-Text leggero e ottimizzato.  
* Il componente di diarizzazione attribuisce ogni blocco di testo trascritto al rispettivo speaker in millisecondi.

## **Stadio 2: Ragionamento e Azione Real-Time (Local SLM)**

* Il testo trascritto viene passato a uno **Small Language Model (SLM)** locale con footprint ridotto (\~4 miliardi di parametri effettivi).  
* L'SLM viene eseguito tramite runtime di inferenza locale (es. Ollama) consentendo di:  
  * Analizzare la grammatica e correggere errori di trascrizione in tempo reale.  
  * Eseguire l'estrazione automatica di entità, keyword e decisioni prese durante la riunione.  
  * Eseguire chiamate a funzioni/tool locali (Function Calling) per attivare workflow operativi senza alcun passaggio di dati verso l'esterno.

# **5\. Tabella Comparativa delle Soluzioni**

| Caratteristica | Cloud Conferencing Live | Registratore Smartphone Offline | Pipeline Multi-Mic Post-Elaborazione | Pipeline Edge AI Locale (2 Stadi) |
| :---- | :---- | :---- | :---- | :---- |
| **Latenza** | Real-Time (\< 2 sec) | Differita (Post-registrazione) | Differita (Elaborazione Batch) | Near Real-Time (\< 3 sec) |
| **Privacy & Locale** | Bassa / Dipendente da terzi | Alta (Elaborazione on-device) | Totale (100% Offline e Locale) | Totale (100% Offline e Edge) |
| **Gestione Multi-Speaker (6+ voci)** | Media (Confusione su sovrapposizioni) | Limitata (Ottimale per 2-3 voci) | Eccellente (Sincronizzazione multi-traccia) | Buona / Molto Buona |
| **Costo & Complessità Hardware** | Abbonamento ricorrente / Hardware base | Hardware esistente / Zero configurazione | Costo hardware ridotto / Complessità media | Costo hardware contenuto / Setup tecnico |

# **6\. Architettura "Acoustic Sensor Fusion" Multi-Sorgente e Metadati JSON**

* **Principio Edge Capture**: I dispositivi sul campo (smartphone in modalità aereo, registratori SD economici, microfoni d'impianto) agiscono esclusivamente come sensori passivi ("orecchie stupide") registrando in locale a basso consumo energetico, senza app pesanti in background.  
* **Mappatura Topologica (Prevenzione dell'Errore Umano)**: File di configurazione JSON/YAML che associa ogni sorgente audio a un target/ruolo e a una priorità (es. postazione specifica, relatore, ambiente di backup).  
* **Correzione del Clock Drift**: Allineamento temporale tramite cross-correlazione dei transienti sonori su finestre mobili (es. ogni 5-10 minuti) con micro-time-stretching per compensare la deriva dei quarzi interni di dispositivi diversi.  
* **Auto-Mixing vs Somma (Evitare il Comb Filtering)**: Nelle applicazioni vocali non si sommano mai due tracce ambientali (per evitare cancellazioni di fase dovute ai ritardi acustici nell'aria); si applica una logica stile Auto-Mixer Dugan che analizza il rapporto segnale/rumore (SNR) nel range vocale (300 Hz \- 3,4 kHz) su finestre di \~50 ms e attiva solo la sorgente più pulita per ciascun interlocutore.  
* **Differenza con la Musica Live / Sala Prove**: Per la musica è indispensabile un unico clock hardware condiviso (Word Clock, Dante/AES67 o mixer digitali multitraccia su SD) perché sfasamenti anche inferiori al millisecondo alterano fase e timbrica.  
* **Schema di Output Semantico (Evoluzione dei Concetti MPEG-7)**: Generazione di metadati strutturati in JSON con timespan (start, end), ruoli/speaker, confidence, embedding timbrici/vocali e ontologie di eventi sonori, separando l'elaborazione audio deterministica a bassa latenza (C++/Rust/DSP su Edge/Kernel RT) dai microservizi di orchestrazione e API (container/Kubernetes).

# **7\. Ecosistema di Ricerca e Riferimenti Tecnologici (Italia e Mondo)**

## **Ricerca in Italia**

* **Fondazione Bruno Kessler (FBK, Trento \- unità SpeechTek)**: Pionieri europei del Distant Speech Recognition e dei Cooperative Ad-Hoc Microphone Arrays.  
* **Università Politecnica delle Marche (UnivPM)**: Ricerca avanzata su Overlapped Speech Detection e diarizzazione multi-microfono.  
* **Politecnico di Milano (ISPL \- Image and Sound Processing Lab)**: Elaborazione acustica dei segnali e localizzazione spaziale del suono.

## **Riferimenti Internazionali e Benchmark**

* **CHiME Challenge**: Benchmark internazionale per la trascrizione multi-microfono in ambienti acustici reali e rumorosi (pipeline open basate su ESPnet e SpeechBrain).  
* **Guided Source Separation (GSS) e Blind Synchronization**: Algoritmi per la separazione guidata delle sorgenti e la sincronizzazione cieca di array di microfoni asincroni (es. Paderborn University).  
* **Robotica e Machine Hearing (ROS 2 \+ ODAS \- Open embeddeD Audition System)**: Calcolo del Time Difference of Arrival (TDOA) su array geometrici per localizzazione spaziale 3D (azimut/elevazione) delle sorgenti sonore.

# **8\. Stack Open-Source per il Prototipo (Python & Edge AI)**

| Fase Pipeline | Librerie / Tool Consigliati | Scopo Operativo |
| :---- | :---- | :---- |
| **Fase 1: Acquisizione & VAD** | ffmpeg, pydub, webrtcvad, silero-vad | Conversione WAV 16kHz mono, rilevamento attività vocale ultra-leggero e scarto silenzi. |
| **Fase 2: Sincro & Clock Drift** | scipy.signal.correlate, librosa, pyrubberband | Cross-correlazione dei picchi, allineamento temporale finestrato e time-stretching senza pitch shift. |
| **Fase 3: Pulizia & Separazione** | noisereduce, DeepFilterNet, SpeechBrain, ESPnet | Abbattimento rumori stazionari/non stazionari, dereverberazione e Guided Source Separation. |
| **Fase 4: Diarizzazione & STT** | pyannote.audio, faster-whisper, NVIDIA NeMo | Diarizzazione multi-speaker, Overlapped Speech Detection e trascrizione veloce con timestamp a livello di parola. |
| **Fase 5: Tagging & SLM Locale** | CLAP, AST, Ollama (Nemotron Bolt E4B / SLM) | Classificazione eventi acustici/timbri in JSON, pulizia testuale, estrazione entità e function calling locale. |

* **Fase 1 \- Acquisizione e Pre-processing Audio**: *ffmpeg* / *pydub* (conversione standardizzata WAV 16kHz mono), *webrtcvad* o *silero-vad* (Voice Activity Detection ultra-leggero per scartare i silenzi).  
* **Fase 2 \- Sincronizzazione e Correzione Clock Drift**: *scipy.signal.correlate* / *librosa* (calcolo cross-correlazione dei picchi e allineamento finestrato), *pyrubberband* (time-stretching senza alterazione del pitch per compensare la deriva temporale tra registratori).  
* **Fase 3 \- Pulizia, Dereverberazione e Separazione**: *noisereduce* / *DeepFilterNet* (abbattimento rumore stazionario e non stazionario in real-time/locale), *SpeechBrain* / *ESPnet* (implementazioni open di Guided Source Separation e beamforming).  
* **Fase 4 \- Diarizzazione e Speech-to-Text**: *pyannote.audio* (diarizzazione multi-speaker e rilevamento sovrapposizioni vocali), *faster-whisper* (trascrizione veloce su GPU/CPU tramite CTranslate2 con word-level timestamps) oppure *NVIDIA NeMo* / *Nemotron Transcribe* (modelli end-to-end multi-speaker).  
* **Fase 5 \- Tagging Semantico, Timbri e Ragionamento Locale**: *CLAP* (laion-clap) o *AST* (Audio Spectrogram Transformer su AudioSet) per classificare eventi acustici e timbri strumentali/ambientali in JSON; *Ollama* \+ Small Language Models locali (es. *Nemotron Bolt E4B* da \~4B parametri effettivi) per estrazione entità, pulizia testuale e function calling privacy-first.

# **9\. Casi d'Uso Strategici (Domini Applicativi)**

* **Sanità & Studi Clinici (Privacy-First / Air-Gapped)**: trascrizione e diarizzazione locale di colloqui medico-paziente o consulti multidisciplinari senza invio di dati sensibili al cloud, integrabile con Small Language Model locali per la strutturazione dei referti.  
* **Pubblica Amministrazione & Consigli Comunali (Civic Tech)**: verbalizzazione automatica e indicizzazione per relatore e argomento di sedute consiliari, assemblee pubbliche e commissioni usando i microfoni d'aula esistenti affiancati a dispositivi di backup.  
* **Eventi Aziendali, Tavole Rotonde & Giornalismo**: acquisizione multi-punto (smartphone, registratori tascabili, PC) durante panel con più relatori o conferenze stampa, con selezione dinamica della traccia più pulita per garantire citazioni verbatim affidabili anche in caso di interruzioni dei servizi cloud.  
* **Accessibilità & Didattica Universitaria**: sottotitolazione e generazione di appunti strutturati per lezioni, seminari e laboratori in aule grandi e riverberanti.  
* **Robotica & Edge IoT (Machine Hearing)**: pre-elaborazione audio leggera per robot o chioschi interattivi che isolano la voce dell'interlocutore dal rumore ambientale prima di passare i comandi a un modello locale.

# **10\. Sostenibilità e Finanziamento Open-Source**

* **GitHub Sponsors (Tier Istituzionali)**: strutturazione di piani di sponsorizzazione mensile dedicati a studi professionali, PMI o enti che adottano il codice e richiedono supporto prioritario o co-progettazione della roadmap.  
* **Bandi Europei a Cascata (FSTP / Cascade Funding)**: partecipazione a call dedicate a sviluppatori singoli, ricercatori indipendenti e micro-progetti open-source (es. iniziative NGI / NLnet) con contributi a fondo perduto e rendicontazione snella.  
* **Modello Open-Core & Integrazione**: mantenimento del motore base 100% open-source e gratuito, affiancato da pacchetti di installazione e integrazione chiavi in mano per strutture prive di personale tecnico interno.  
* **Co-progettazione R\&S**: utilizzo di prototipi dimostrabili su Google Colab per attivare collaborazioni tecniche con centri di ricerca, osservatori universitari e PMI innovatrici.