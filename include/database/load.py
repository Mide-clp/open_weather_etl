import logging
from airflow.providers.postgres.hooks.postgres import PostgresHook
from psycopg2.extras import execute_batch

logger = logging.getLogger("airflow.task")

class WeatherDatabaseLoader:
    def __init__(self, conn_id: str = "postgres_default"):
        self.hook = PostgresHook(postgres_conn_id=conn_id)

    def execute_transactional_load(self, load_manifest: list[tuple]):
        """
        Executes a sequence of batch upserts within a single atomic transaction.
        :param load_manifest: List containing a tuple of (sql_query, list_of_dicts)
        """
        conn = self.hook.get_conn()
        conn.autocommit = False # Start transaction
        
        try:
            with conn.cursor() as cur:
                for query, data in load_manifest:
                    if not data:
                        continue
                    table = query.strip().split()[2]
                    logger.info(f"Upserting {len(data)} records into {table}")
                    # Batch execution
                    execute_batch(cur, query, data, page_size=1000)
                
                conn.commit() # Atomic commit
                logger.info("Transaction committed: All tables updated successfully.")
                
        except Exception as e:
            conn.rollback() # Undo everything if any table fails
            logger.error(f"Transaction failed. Rolling back changes. Error: {e}")
            raise 
        finally:
            conn.close()