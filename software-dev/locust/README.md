# locust Gallery

`locust` HTTP 负载测试案例库（**8**）：本地 http.server + LocalRunner，无 Web UI。

```bash
cd Gallery_Taxonomy/software-dev/locust
pip install -r requirements.txt
python3 examples/httpuser_get_ok.py
python3 scripts/verify_examples.py
python3 scripts/build_content.py
npm run dev   # :4538
```
