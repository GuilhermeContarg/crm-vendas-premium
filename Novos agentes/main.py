from agent_reader import ReaderAgent
from agent_organizer import OrganizerAgent
from agent_exporter import ExporterAgent
import os
import shutil
from dotenv import load_dotenv

def run_system(source_type=None, path_or_id=None, export_local=True, export_drive=False, export_github=False, logger_func=print):
    """
    Runs the full agent pipeline.
    :param source_type: 'DRIVE' or 'LOCAL'.
    :param path_or_id: Drive Folder ID or Local Folder Path.
    :param export_local: Boolean, save to disk.
    :param export_drive: Boolean, save to Drive.
    :param logger_func: Function to handle logs.
    """
    def log(msg):
        logger_func(msg)

    load_dotenv()
    temp_dir = os.path.join(os.getcwd(), "temp_downloads")
    
    try:
        # Defaults from .env
        if not source_type:
            source_type = os.getenv("SOURCE_TYPE", "DRIVE").upper()
        if not path_or_id:
            if source_type == "LOCAL":
                path_or_id = os.getenv("LOCAL_FOLDER_PATH", "./input_data")
            else:
                path_or_id = os.getenv("GOOGLE_DRIVE_FOLDER_ID")

        # 1. Reader Agent
        log(f"--- STEP 1: READING ({source_type}) ---")
        reader = ReaderAgent()

        if source_type == "DRIVE" or export_drive:
            try:
                reader.authenticate()
            except Exception as e:
                log(f"CRITICAL: Authentication failed: {e}")
                if source_type == "DRIVE": return "Error: Auth Failed"

        if source_type == "DRIVE":
            files = reader.list_files(folder_id=path_or_id, source_type="DRIVE")
            if not files:
                log("No files found in Drive.")
            else:
                log(f"Downloading {len(files)} files from Drive...")
                download_count = 0
                for f in files:
                    local_path = reader.download_file(f['id'], f['name'], temp_dir)
                    if local_path:
                        f['local_path'] = local_path
                        download_count += 1
                log(f"Downloaded {download_count} files.")
        else:
            files = reader.list_files(override_path=path_or_id, source_type="LOCAL")
            for f in files:
                f['local_path'] = f['id']

        if not files:
            log("System: Stopping - No files to process.")
            return None

        log(f"Total files identified: {len(files)}")

        # 2. Organizer Agent
        log("\n--- STEP 2: ORGANIZING ---")
        organizer = OrganizerAgent()
        processed_df = organizer.process_data(files, logger_func=log)

        if processed_df.empty:
            log("System: Stopping - No data could be extracted.")
            return None

        # 3. Exporter Agent
        log("\n--- STEP 3: EXPORTING ---")
        exporter = ExporterAgent()

        filename = "relatorio_final.csv"
        if source_type == "LOCAL" and path_or_id and os.path.isdir(path_or_id):
            output_path = os.path.join(path_or_id, filename)
        else:
            output_path = filename

        csv_file = exporter.export_to_csv(processed_df, output_path)

        if export_local and csv_file:
            log(f"Relatório gerado em: {csv_file}")

        if export_drive and csv_file:
            log("Uploading to Google Drive...")
            dest_id = path_or_id if source_type == "DRIVE" else None
            exporter.upload_to_drive(csv_file, folder_id=dest_id)
            log("Upload para Drive concluído.")

        github_token = os.getenv("GITHUB_TOKEN")
        if export_github and github_token and csv_file:
            log("Conectando ao GitHub...")
            exporter.connect_github()
            exporter.upload_to_github(csv_file)
            log("Upload para GitHub concluído.")
        elif export_github and not github_token:
            log("Aviso: GITHUB_TOKEN não configurado.")

        log("--- EXECUTION FINISHED ---")
        return csv_file

    except Exception as e:
        log(f"CRITICAL SYSTEM ERROR: {e}")
        return None
    finally:
        # Cleanup
        if os.path.exists(temp_dir):
            log("Limpando arquivos temporários...")
            shutil.rmtree(temp_dir)

def main():
    run_system()

if __name__ == "__main__":
    main()
