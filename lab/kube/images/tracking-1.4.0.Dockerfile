FROM corvane-portal:latest
ADD svc.py /srv/svc.py
ENTRYPOINT ["python3", "/srv/svc.py"]
