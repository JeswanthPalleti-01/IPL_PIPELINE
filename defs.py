from dagster import Definitions, job, op, OpExecutionContext
from dagster_dbt import DbtCliResource
import os


DBT_PROJECT_DIR = os.path.dirname(os.path.abspath(__file__)) 


dbt = DbtCliResource(
    project_dir=DBT_PROJECT_DIR,
    profile="ipl_dbt_project", 
    target="dev"
)


def run_dbt_command_raw(dbt: DbtCliResource, context: OpExecutionContext, command: list):
    """
    Executes a dbt command using the raw dbt.cli().run() method to bypass
    asset event streaming and fix the manual stream reading issues.
    """
    context.log.info(f"Executing raw dbt command: dbt {' '.join(command)}")
    
  
    dbt_invocation = dbt.cli(
        command, 
        context=context,
    )

    result = dbt_invocation.wait()
    
    
    if result.process.returncode != 0:
        
        raise Exception(f"DBT command failed with return code {result.process.returncode}. Check the Dagster captured_logs for dbt STDERR output.")

    context.log.info(f"DBT command completed successfully.")


@op(tags={"dbt": "seed"})
def dbt_seed_op(context: OpExecutionContext, dbt: DbtCliResource):
    """Loads the team_name_mapping seed file into the database."""
    context.log.info("Starting dbt seed...")
    
    run_dbt_command_raw(dbt, context, ["seed"])

@op(tags={"dbt": "run"})
def dbt_run_op(context: OpExecutionContext, dbt: DbtCliResource, dependency=None):
    """Runs all staging and analytics models."""
    context.log.info("Starting dbt run...")
    run_dbt_command_raw(dbt, context, ["run"])


@op(tags={"dbt": "test"})
def dbt_test_op(context: OpExecutionContext, dbt: DbtCliResource, dependency=None):
    """Executes all dbt data quality tests."""
    context.log.info("Starting dbt tests...")
    run_dbt_command_raw(dbt, context, ["test"])


@job(name="ipl_dbt_data_pipeline")
def dbt_pipeline_job():
    """The main dbt pipeline: Seed data, build models, and run quality tests."""

    seed_result = dbt_seed_op()
    run_result = dbt_run_op(dependency=seed_result)
    dbt_test_op(dependency=run_result)            


defs = Definitions(
    jobs=[dbt_pipeline_job], 
    resources={"dbt": dbt},
)
