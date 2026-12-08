import grpc, yaml, json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pyvelociraptor import api_pb2, api_pb2_grpc

TOKEN = open("wrapper.token").read().strip()
CLIENT_ID = "C.1914fd6da8c104fa"
ARTIFACTS = ["Linux.Network.Netstat", "Linux.Sys.Pslist", "Linux.Sys.LastUserLogin"]

def run_vql(q):
    cfg = yaml.safe_load(open("api.config.yaml"))
    creds = grpc.ssl_channel_credentials(
        root_certificates=cfg["ca_certificate"].encode(),
        private_key=cfg["client_private_key"].encode(),
        certificate_chain=cfg["client_cert"].encode())
    opts = (("grpc.ssl_target_name_override", "VelociraptorServer"),)
    out = []
    with grpc.secure_channel(cfg["api_connection_string"], creds, opts) as ch:
        stub = api_pb2_grpc.APIStub(ch)
        req = api_pb2.VQLCollectorArgs(max_wait=15, Query=[api_pb2.VQLRequest(Name="c", VQL=q)])
        for r in stub.Query(req):
            if r.Response:
                out.extend(json.loads(r.Response))
    return out

class H(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.headers.get("X-Token") != TOKEN or self.path != "/collect":
            self.send_response(403); self.end_headers(); return
        arts = ",".join("'%s'" % a for a in ARTIFACTS)
        q = "SELECT collect_client(client_id='%s', artifacts=[%s]) AS flow FROM scope()" % (CLIENT_ID, arts)
        res = run_vql(q)
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(res, default=str).encode())

HTTPServer(("0.0.0.0", 9100), H).serve_forever()
