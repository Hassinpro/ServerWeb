import socket
import yaml 
import logging
import os
import sys

CONFIG_FILE = "serverFradi_config.yaml"

#carica e trasforma il file YAML in dati utilizzabili da Python
def load_config():
    try:
        with open(CONFIG_FILE, 'r') as file:
            return yaml.safe_load(file)
    except FileNotFoundError:
        print(f"Il file di configurazione '{CONFIG_FILE}' non è stato trovato.")
        sys.exit(1)

#configura dove e come salvare i messaggi di errore e di avvio (nel file server.log)
def setup_logging(log_config):
    level_str = log_config.get('level', 'INFO').upper()
    log_level = getattr(logging, level_str, logging.INFO)
    log_file = log_config.get('file', 'server.log')
    
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s --- %(levelname)s --- %(message)s',
        handlers=[logging.FileHandler(log_file), logging.StreamHandler(sys.stdout)]
    )
#la funzione principale che accende il server, resta in ascolto e invia le pagine web
def start_server():
    config = load_config()

    server_cfg = config.get('server', {})

    host = "127.0.0.1" 
    port = server_cfg.get('port', 8080)
    max_connections = server_cfg.get('max_connections', 5)
     
    static_dir = config.get('static_dir', './public')
    
    routes = config.get('routes', []) 
    mime_types = config.get('mime_types', {})
    
    setup_logging(config.get('logging', {}))

    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server_socket.bind((host, port))
        server_socket.listen(max_connections)
        logging.info(f"Server avviato su http://{host}:{port}")
    except Exception as e:
        logging.error(f"Errore avvio: {e}")
        sys.exit(1)

    while True:
        client_socket, client_address = server_socket.accept()
        try:
            request_data = client_socket.recv(1024).decode('utf-8')
            if not request_data:
                continue

            first_line = request_data.split('\r\n')[0].split()
            if len(first_line) >= 2:
                method = first_line[0]
                path = first_line[1]
                
                filename = None
                for r in routes:
                    if r.get('path') == path:
                        filename = r.get('file')
                        break
                
                if not filename:
                    filename = path.strip('/') if path != "/" else "index.html"
                
                filepath = os.path.join(static_dir, filename)
                
                if os.path.exists(filepath) and os.path.isfile(filepath):
                    with open(filepath, 'rb') as f:
                        content = f.read()
                    _, ext = os.path.splitext(filepath)
                    ctype = mime_types.get(ext, "text/plain")
                    header = f"HTTP/1.1 200 OK\r\nContent-Type: {ctype}\r\nContent-Length: {len(content)}\r\n\r\n"
                    client_socket.sendall(header.encode('utf-8') + content)
                else:
                    body = "<h1>404 Not Found</h1>"
                    header = f"HTTP/1.1 404 Not Found\r\nContent-Length: {len(body)}\r\n\r\n"
                    client_socket.sendall(header.encode('utf-8') + body.encode('utf-8'))
        except Exception as e:
            logging.error(f"Errore: {e}")
        finally:
            client_socket.close()

if __name__ == "__main__":
    start_server()