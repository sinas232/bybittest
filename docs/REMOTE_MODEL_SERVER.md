# Private GPU semantic-analysis server

The Telegram observer can stay on a small server while an Ollama multilingual
instruction model runs on a separate GPU host. Do **not** expose Ollama port
11434 to the public internet: its API has no application-level authentication.
Use the restricted SSH tunnel below. Observed Telegram text then travels only
inside SSH and the application still connects to a loopback URL.

## Recommended topology

```text
small Telegram observer
  127.0.0.1:11435
       | encrypted restricted SSH local-forward
       v
GPU model host
  127.0.0.1:11434 (Ollama, never public)
```

Model sizing is hardware-dependent. A quantized multilingual 14B instruction
model is a practical middle profile; a 32B profile generally needs a much
larger GPU/RAM budget. Confirm actual model memory usage on the selected host.
The model is advisory only: deterministic Python safety and evidence validation
remain authoritative.

## GPU host

1. Install the correct vendor GPU driver and Ollama.
2. Keep Ollama bound to `127.0.0.1:11434`.
3. Pull the chosen model, for example `qwen2.5:14b` or `qwen2.5:32b`.
4. Create a dedicated SSH account:

```bash
sudo adduser --disabled-password --gecos '' model
```

Obtain the observer's **public** key only. Add one line to
`/home/model/.ssh/authorized_keys`, prefixing that public key with:

```text
restrict,port-forwarding,permitopen="127.0.0.1:11434"
```

Set permissions:

```bash
sudo chown -R model:model /home/model/.ssh
sudo chmod 700 /home/model/.ssh
sudo chmod 600 /home/model/.ssh/authorized_keys
```

Firewall SSH to the observer's fixed IP where possible. Do not open 11434.

## Observer host

Generate a dedicated key; never paste its private half into chat:

```bash
ssh-keygen -t ed25519 -f /root/.ssh/arox_model_ed25519 -N '' -C arox-model-tunnel
cat /root/.ssh/arox_model_ed25519.pub
```

After installing that public key on the GPU host, make one interactive SSH
connection and manually verify its host fingerprint through an independent
channel. This populates `known_hosts` for `StrictHostKeyChecking=yes`.

Copy `scripts/systemd/arox-model-tunnel.service.example` to
`/etc/systemd/system/arox-model-tunnel.service`, replace `MODEL_HOST`, then:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now arox-model-tunnel.service
curl --fail http://127.0.0.1:11435/api/tags
```

Configure the observer:

```env
SEMANTIC_ANALYSIS_ENABLED=true
SEMANTIC_MODEL_PROVIDER=ollama
SEMANTIC_MODEL_URL=http://127.0.0.1:11435
SEMANTIC_MODEL_NAME=qwen2.5:14b
SEMANTIC_MODEL_TIMEOUT=180
SEMANTIC_MODEL_KEEP_ALIVE=30m
SEMANTIC_MODEL_NUM_CTX=8192
SEMANTIC_MODEL_NUM_PREDICT=800
SEMANTIC_FAILURE_COOLDOWN=60
SEMANTIC_CONFIDENCE_THRESHOLD=0.75
SEMANTIC_ALLOW_REMOTE_ENDPOINT=false
```

`SEMANTIC_ALLOW_REMOTE_ENDPOINT` stays false because the application endpoint
is loopback; SSH handles the remote hop. If the tunnel/model fails, a circuit
breaker avoids repeated long timeouts and the deterministic scenario engine
continues the audit.

## Verification

Test one strict-JSON inference through the tunnel:

```bash
curl --fail http://127.0.0.1:11435/api/chat \
  -H 'Content-Type: application/json' \
  -d '{"model":"qwen2.5:14b","stream":false,"format":"json","messages":[{"role":"user","content":"Return JSON: {\"ok\": true}"}]}'
```

Then restart the audit service. Logs contain `FEATURE_TEST start` and
`FEATURE_TEST result`; exported edge evidence includes the validated
`intelligence` JSON, model name, confidence, grounded quotes, input, expected
result, probe id, and observed response.
