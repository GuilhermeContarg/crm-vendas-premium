import pandas as pd
import xmltodict
import os
import csv
import re

class OrganizerAgent:
    def process_data(self, files, logger_func=print):
        """
        Reads content from files (XML/Excel) and organizes them into a DataFrame.
        """
        def log(msg):
            logger_func(msg)

        log("Organizer Agent: Processing data...")
        extracted_data = []

        for file_info in files:
            file_path = file_info.get("local_path", file_info.get("id"))
            if not os.path.exists(file_path):
                log(f"Skipping {file_info['name']}: File not found locally.")
                continue

            try:
                data = None
                if file_path.lower().endswith('.xml'):
                    data = self._parse_xml(file_path)
                elif file_path.lower().endswith(('.xlsx', '.xls')):
                    data = self._parse_excel(file_path)
                elif file_path.lower().endswith('.csv'):
                    data = self._parse_csv(file_path)
                
                if data:
                    data['Nome Arquivo'] = file_info['name']
                    extracted_data.append(data)
            except Exception as e:
                log(f"Error processing {file_info['name']}: {e}")

        df = pd.DataFrame(extracted_data)
        expected_cols = ['Nome Arquivo', 'Faturamento', 'Impostos (Total)', 'Aliquota', 'Base Calculo', 'Retencoes', 'Valor Liquido']
        for col in expected_cols:
            if col not in df.columns:
                df[col] = 0.0

        df = df[expected_cols].fillna(0)
        log(f"Organizer Agent: Processed {len(df)} records.")
        return df

    def _parse_number(self, val_str):
        if isinstance(val_str, (int, float)):
            return float(val_str)
        if not val_str:
            return 0.0

        try:
            clean_str = re.sub(r'[^\d,.-]', '', str(val_str))
            if '.' in clean_str and ',' in clean_str:
                dot_idx = clean_str.rfind('.')
                comma_idx = clean_str.rfind(',')
                if comma_idx > dot_idx:
                    clean_str = clean_str.replace('.', '').replace(',', '.')
                else:
                    clean_str = clean_str.replace(',', '')
            elif ',' in clean_str:
                if len(clean_str) - clean_str.rfind(',') == 3:
                    clean_str = clean_str.replace(',', '.')
                else:
                    clean_str = clean_str.replace(',', '')
            return float(clean_str)
        except Exception:
            return 0.0

    def _parse_xml(self, file_path):
        try:
            with open(file_path, 'rb') as f:
                doc = xmltodict.parse(f)
            nfe = doc.get('nfeProc', {}).get('NFe', {}).get('infNFe', {}) or doc.get('NFe', {}).get('infNFe', {})
            total = nfe.get('total', {}).get('ICMSTot', {})
            faturamento = self._parse_number(total.get('vNF', 0))
            impostos = self._parse_number(total.get('vTotTrib', 0))
            if impostos == 0:
                 impostos = (self._parse_number(total.get('vICMS', 0)) +
                            self._parse_number(total.get('vIPI', 0)) +
                            self._parse_number(total.get('vPIS', 0)) +
                            self._parse_number(total.get('vCOFINS', 0)))
            base_calc = self._parse_number(total.get('vBC', 0))
            return {'Faturamento': faturamento, 'Impostos (Total)': impostos, 'Aliquota': 0.0, 'Base Calculo': base_calc, 'Retencoes': 0.0, 'Valor Liquido': faturamento}
        except Exception:
            return None

    def _parse_excel(self, file_path):
        try:
            df = pd.read_excel(file_path)
            df.columns = df.columns.astype(str).str.lower()
            faturamento = 0.0
            impostos = 0.0
            for col in df.columns:
                if 'total' in col or 'valor' in col:
                    faturamento = df[col].apply(self._parse_number).sum()
                    break
            for col in df.columns:
                if 'imposto' in col or 'tributo' in col:
                    impostos = df[col].apply(self._parse_number).sum()
                    break
            return {'Faturamento': faturamento, 'Impostos (Total)': impostos, 'Aliquota': 0.0, 'Base Calculo': faturamento, 'Retencoes': 0.0, 'Valor Liquido': faturamento - impostos}
        except Exception:
            return None

    def _parse_csv(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                f.seek(0)
                try:
                    dialect = csv.Sniffer().sniff(content[:2048])
                    delimiter = dialect.delimiter
                except:
                    delimiter = ';'

                reader = csv.DictReader(f, delimiter=delimiter)
                rows = list(reader)
            
            faturamento = 0.0
            impostos = 0.0
            base_calc = 0.0

            # Simple heuristic for DictReader
            for row in rows:
                for k, v in row.items():
                    key_lower = str(k).lower()
                    if 'valor' in key_lower or 'total' in key_lower or 'faturamento' in key_lower:
                        val = self._parse_number(v)
                        faturamento += val
                        base_calc += val
                    if 'imposto' in key_lower or 'tributo' in key_lower or 'tax' in key_lower:
                        impostos += self._parse_number(v)

            return {
                'Faturamento': faturamento,
                'Impostos (Total)': impostos,
                'Aliquota': 0.0,
                'Base Calculo': base_calc,
                'Retencoes': 0.0,
                'Valor Liquido': faturamento - impostos
            }
        except Exception as e:
            print(f"CSV Parse Error: {e}")
            return None
