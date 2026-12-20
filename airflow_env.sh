# İstifadə: source airflow_env.sh  (lab4 qovluğunda)
source .venv/bin/activate
export AIRFLOW_HOME="$PWD/.airflow"
export AIRFLOW__CORE__DAGS_FOLDER="$PWD/dags"
export AIRFLOW__CORE__LOAD_EXAMPLES=False
export AIRFLOW__CORE__SIMPLE_AUTH_MANAGER_ALL_ADMINS=True  # yalnız lokal: login tələb etmir
export AIRFLOW__API__HOST=127.0.0.1                        # UI yalnız bu kompüterdən açılır
export PIPELINE_SOURCE=airflow                             # pipeline.log-da mənbəni göstərir
# macOS: fork edilmiş proseslərin çökməməsi üçün
export OBJC_DISABLE_INITIALIZE_FORK_SAFETY=YES
export NO_PROXY="*"
