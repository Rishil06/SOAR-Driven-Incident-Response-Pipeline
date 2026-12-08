import json, os, ssl, urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
KEY = os.environ["IRIS_KEY"]
TOKEN = open("/home/ubuntu/velociraptor/wrapper.token").read().strip()
CTX = ssl._create_unverified_context()
def iris(path, body):
    r = urllib.request.Request("https://localhost" + path, data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r, context=CTX))
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.headers.get("X-Token") != TOKEN or self.path != "/note":
            self.send_response(403); self.end_headers(); return
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        cid = int(d["case_id"])
        try:
            f = iris("/case/notes/directories/add?cid=%d" % cid, {"name": "Evidence Collection", "parent_id": None})
            text = "Flow ID: %s\nClient: %s\nArtifacts: Netstat, Pslist, LastUserLogin" % (d["flow_id"], d.get("client_id", "unknown"))
            n = iris("/case/notes/add?cid=%d" % cid, {"note_title": "Velociraptor Collection", "note_content": text, "directory_id": f["data"]["id"]})
            out, code = {"status": n["status"], "note_id": n["data"]["note_id"]}, 200
        except Exception as e:
            out, code = {"status": "error", "message": str(e)}, 500
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.end_headers()
        self.wfile.write(json.dumps(out).encode())
HTTPServer(("0.0.0.0", 9101), H).serve_forever()
