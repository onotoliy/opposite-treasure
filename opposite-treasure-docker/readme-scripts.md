# Examples for test.py

**PowerShell (Windows) quoting rules**  
- Wrap the JSON value in **single quotes** `'...'`
- Escape every `"` inside JSON with a backtick: `` `" ``
- For multiline JSON, put a backtick `` ` `` at the end of each line that continues the command

## Windows

```shell
py test.py --username treasurer --password treasurer --method CREATE_EVENT --object "{\"name\":\"Событие\",\"contribution\":0.0,\"deadline\":\"2026-06-29T04:59:00Z\",\"author\":{\"uuid\":\"\",\"name\":\"\"}}"
```


```powershell
# Single-line
py test.py --username user --password pass --method CREATE_DEPOSIT `
    --object '{\"username\":\"9146381079\",\"firstName\":\"Анатолий\"}'
```


```bash
# Bash / Git Bash
python test.py --username user --password pass --method CREATE_DEPOSIT --object '{"username":"9146381079","firstName":"Анатолий"}'

python test.py \
  --username user \
  --password pass \
  --method CREATE_EVENT \
  --object '{
    "name":"Событие",
    "contribution":0.0,
    "deadline":"2026-06-29T04:59:00Z",
    "author":{"uuid":"","name":""}
  }'
```