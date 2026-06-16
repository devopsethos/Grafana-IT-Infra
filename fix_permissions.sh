#!/bin/bash

echo "====================================================="
echo "   FIX EVERYTHING: Grafana Users, Dashboard, Alerts  "
echo "====================================================="

BASE_DIR=$(pwd)

echo ""
echo "[1] Fix Grafana main data folder (owner 472)..."
sudo chown -R 472:472 $BASE_DIR/grafana/data
sudo chmod -R 775 $BASE_DIR/grafana/data

echo ""
echo "[2] Fix grafana.db (user, password, orgs, dashboards)..."
if [ -f "$BASE_DIR/grafana/data/grafana.db" ]; then
    sudo chown 472:472 $BASE_DIR/grafana/data/grafana.db
    sudo chmod 600 $BASE_DIR/grafana/data/grafana.db
fi

echo ""
echo "[3] Fix subfolder user-related (sessions, alerting, png)..."
sudo chown -R 472:472 $BASE_DIR/grafana/data/sessions 2>/dev/null
sudo chown -R 472:472 $BASE_DIR/grafana/data/alerting 2>/dev/null
sudo chown -R 472:472 $BASE_DIR/grafana/data/png 2>/dev/null
sudo chown -R 472:472 $BASE_DIR/grafana/data/plugins 2>/dev/null
sudo chmod -R 775 $BASE_DIR/grafana/data/sessions 2>/dev/null
sudo chmod -R 775 $BASE_DIR/grafana/data/alerting 2>/dev/null
sudo chmod -R 755 $BASE_DIR/grafana/data/plugins 2>/dev/null

echo ""
echo "[4] Fix provisioning (dashboard JSON, datasource YAML)..."
sudo chown -R 472:472 $BASE_DIR/grafana/provisioning
sudo chmod -R 755 $BASE_DIR/grafana/provisioning

echo ""
echo "[5] Fix grafana.ini..."
sudo chown 472:472 $BASE_DIR/grafana/grafana_config/grafana.ini
sudo chmod 644 $BASE_DIR/grafana/grafana_config/grafana.ini

echo ""
echo "[6] Fix Prometheus folder..."
sudo chown -R 1000:1000 $BASE_DIR/prometheus
sudo chmod -R 755 $BASE_DIR/prometheus

echo ""
echo "[7] Fix SNMP exporter config..."
if [ -f "$BASE_DIR/snmp/snmp.yml" ]; then
    sudo chown 1000:1000 $BASE_DIR/snmp/snmp.yml
    sudo chmod 644 $BASE_DIR/snmp/snmp.yml
fi

echo ""
echo "[8] Restart all monitoring containers..."
docker restart mk_grafana
docker restart mk_prometheus
docker restart mk_snmp_exporter
docker restart blackbox

echo ""
echo "====================================================="
echo " ALL PERMISSIONS FIXED (USERS + DASHBOARD + ALERTING)"
echo "====================================================="

docker ps --format 'table {{.Names}}\t{{.Status}}'
