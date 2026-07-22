import csv
import sys
import os
import time
from colorama import Fore, Style, init
from modules.push_executor import PushExecutor
from providers.bitbucket_provider import BitbucketProvider

# Initialize colorama for cross-platform colored output
init(autoreset=True)

class SimpleProgressBar:
    def __init__(self, total):
        self.total = total
        self.current = 0

    def update(self, status_msg=""):
        self.current += 1
        percent = (self.current / self.total) * 100
        bar_length = 20
        filled_length = int(bar_length * self.current // self.total)
        bar = '█' * filled_length + '-' * (bar_length - filled_length)
        
        # Use \r to overwrite the current line
        sys.stdout.write(f'\r{Fore.GREEN}[{bar}] {percent:6.2f}% {Style.RESET_ALL}| {status_msg}')
        sys.stdout.flush()

    def finish(self):
        sys.stdout.write('\n')

class MigrationRunner:
    def __init__(self, csv_path):
        self.csv_path = csv_path
        self.provider = BitbucketProvider()
        self.executor = PushExecutor(self.provider)
        self.results = []

    def run(self):
        if not os.path.exists(self.csv_path):
            print(f"{Fore.RED}Error: CSV file '{self.csv_path}' not found.{Style.RESET_ALL}")
            return

        tasks = []
        try:
            with open(self.csv_path, mode='r', encoding='utf-8') as f:
                reader = csv.reader(f)
                for row in reader:
                    if len(row) == 0 or not row[0].strip():
                        continue
                    if len(row) != 3:
                        print(f"{Fore.YELLOW}Warning: Skipping malformed row: {row}{Style.RESET_ALL}")
                        continue
                    tasks.append({
                        'source_url': row[0].strip(),
                        'source_branch': row[1].strip(),
                        'destination_url': row[2].strip()
                    })
        except Exception as e:
            print(f"{Fore.RED}Error reading CSV: {arg if 'arg' in locals() else e}{Style.RESET_ALL}")
            return

        if not tasks:
            print(f"{Fore.YELLOW}No valid tasks found in CSV.{Style.RESET_ALL}")
            return

        print(f"{Fore.CYAN}Starting migration of {len(tasks)} tasks...{Style.RESET_ALL}")
        
        progress = SimpleProgressBar(len(tasks))

        for task in tasks:
            status = f"Processing {task['source_url'].split('/')[-1]}..."
            progress.update(status)
            
            res = self.execute_task(task)
            self.results.append(res)
            
            # Small delay for visual effect in progress bar
            time.sleep(0.1)

        progress.finish()
        self.print_summary()

    def execute_task(self, task):
        source = task['source_url']
        branch = task['source_branch']
        dest = task['destination_url']
        try:
            return self.executor.force_overwrite_migration(source, branch, dest)
        except Exception as e:
            # Return a dummy result that looks like the real one
            from modules.push_executor import MigrationResult
            return MigrationResult(source, dest, False, str(e))

    def print_summary(self):
        success_count = sum(1 for r in self.results if r.success)
        fail_count = len(self.results) - success_count

        print(f"\n{Fore.CYAN}=========={Style.RESET_ALL}======================================")
        print(f"{Fore.CYAN}MIGRATION SUMMARY{Style.RESET_ALL}")
        print(f"{Fore.CYAN}=========={Style.RESET_ALL}=======================================")
        print(f"Total Tasks:     {len(self.results)}")
        print(f"{Fore.GREEN}✅ Succeeded:     {success_count}{Style.RESET_ALL}")
        print(f"{Fore.RED}❌ Failed:        {fail_count}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}=========={Style.RESET_ALL}=======================================")

        failed_tasks = [r for r in self.results if not r.success]
        if failed_tasks:
            print(f"\n{Fore.RED}Detailed Failures:{Style.RESET_ALL}")
            for r in failed_tasks:
                print(f"- {r.source_url} -> {r.error_message}")
            print(f"{Fore.CYAN}=========={Style.RESET_ALL}=======================================")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(f"{Fore.RED}Usage: python run_migration.py <path_to_csv>{Style.RESET_ALL}")
        sys.exit(1)

    runner = MigrationRunner(sys.argv[1])
    runner.run()
