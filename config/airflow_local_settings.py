import sys,os,psutil,tempfile

# Get the current process info
current_process = psutil.Process(os.getpid())
parent_process = psutil.Process(current_process.ppid())

# Output details about the process
print(f"✅ Current Process ID: {current_process.pid}")
print(f"✅ Parent Process ID: {parent_process.pid}")
print(f"✅ Executing Process Name: {current_process.name()}")
print(f"✅ Parent Process Name: {parent_process.name()}")
print(f"✅ Current Script: {sys.argv[0]}")

# Optionally, print the environment variable related to airflow (just for confirmation)
print(f"✅ AIRFLOW_HOME: {os.environ.get('AIRFLOW_HOME', 'Not Set')}")
sys.path.append(os.path.abspath(os.path.join(os.path.dirname('__file__'),'/home/admin1/Desktop/webscrapping/src/airflow')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname('__file__'),'../../')))
print('*'*100)
os.environ['AIRFLOW_HOME'] = '/home/admin1/Desktop/webscrappin/src/airflow'
temp_dir = tempfile.mkdtemp()

temp_db_path = os.path.join(temp_dir,"My_Shelve_db")
os.environ['TEMP_DB_PATH'] = temp_db_path
print(f"✅ TEMP_DB_PATH: {temp_db_path}")
