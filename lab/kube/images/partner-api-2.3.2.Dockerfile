FROM corvane-portal:2.15-rc6
COPY pip.conf /etc/pip.conf
RUN pip --version || true
RUN rm /etc/pip.conf
COPY svc.py /srv/svc.py
USER 10001
ENTRYPOINT ["python3", "/srv/svc.py"]
