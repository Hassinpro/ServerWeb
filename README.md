Ho usato i socket di base di Python per gestire le connessioni.

Il file serverFradi_config.yaml per tutte le impostazioni. Da lì il server capisce su che porta lavorare, dove trovare i file della pagina web e come comportarsi. Se devo cambiare qualcosa, modifico questo file senza toccare il codice Python.

Ho inserito un sistema che annota tutto quello che succede. Queste note vengono scritte contemporaneamente sia sulla schermata del terminale che in un file di testo chiamato server.log, così se qualcosa va storto so sempre dove guardare.

Come farlo partire ? Assicurati di avere Python sul computer e installa il lettore per i file YAML scrivendo nel terminale: pip install pyyaml, avvia il server scrivendo: python serverFradi.py .Apri il tuo browser e vai all'indirizzo che compare sul terminale, http://127.0.0.1:8080.
