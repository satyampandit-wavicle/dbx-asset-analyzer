"""
Databricks Compute Assessment - Main Entry Point
Supports both standalone execution and Databricks notebook execution
"""

import sys
import logging
import argparse
from typing import Dict, Optional
from datetime import datetime
from databricks.sdk import WorkspaceClient
import pandas as pd

from assessment.compute import ComputeExtractor


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class AssessmentRunner:
    """Wrapper to run compute assessment with configuration"""

    def __init__(self, workspace_client: Optional[WorkspaceClient] = None, config: Optional[Dict] = None) -> None:
        """
        Initialize assessment runner

        Args:
            workspace_client: Databricks WorkspaceClient instance
            config: Configuration dictionary
        """
        self.w = workspace_client if workspace_client else WorkspaceClient()
        self.config = config or {}
        self.output_dir = self.config.get('output_dir', 'assessment/output')
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        logger.info("Assessment Runner initialized")
        logger.info(f"Output directory: {self.output_dir}")

    def run_compute_assessment(self) -> Dict[str, pd.DataFrame]:
        """Run compute assessment extraction"""
        logger.info("="*70)
        logger.info("STARTING COMPUTE ASSESSMENT")
        logger.info("="*70)

        # Initialize compute extractor
        extractor = ComputeExtractor(
            workspace_client=self.w,
            output_dir=self.output_dir
        )

        # Run extraction
        results = extractor.extract_all()

        # Log summary
        logger.info("="*70)
        logger.info("COMPUTE ASSESSMENT COMPLETED SUCCESSFULLY")
        logger.info("="*70)
        logger.info(f"Total clusters extracted: {len(results.get('clusters', []))}")
        logger.info(f"Total libraries extracted: {len(results.get('libraries', []))}")
        logger.info(f"Total policies extracted: {len(results.get('policies', []))}")
        logger.info(f"Total instance pools extracted: {len(results.get('pools', []))}")
        logger.info(f"Total init scripts extracted: {len(results.get('init_scripts', []))}")
        logger.info(f"Total permissions extracted: {len(results.get('permissions', []))}")
        logger.info("="*70)

        return results

    def run_all_assessments(self) -> Dict[str, Dict[str, pd.DataFrame]]:
        """Run all assessment modules"""
        logger.info("="*70)
        logger.info("STARTING FULL DATABRICKS ASSESSMENT")
        logger.info("="*70)

        results = {}

        # Run compute assessment
        logger.info("Running compute assessment...")
        results['compute'] = self.run_compute_assessment()

        # TODO:Future: Add other assessment modules here
        # results['storage'] = self.run_storage_assessment()
        # results['jobs'] = self.run_jobs_assessment()
        # results['security'] = self.run_security_assessment()

        logger.info("="*70)
        logger.info("FULL ASSESSMENT COMPLETED")
        logger.info("="*70)

        return results


def parse_args() -> argparse.Namespace:
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description='Run Databricks environment assessment',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
        Examples:
        # Run compute assessment with default output directory
        python main.py

        # Specify custom output directory
        python main.py --output-dir /dbfs/assessment/output

        # Run with debug logging
        python main.py --log-level DEBUG

        Authentication:
        Uses Databricks SDK default authentication chain:
        1. DATABRICKS_HOST and DATABRICKS_TOKEN environment variables
        2. ~/.databrickscfg file
        3. Azure CLI authentication
        4. Default Databricks authentication (when running in notebook)
        """
    )

    parser.add_argument(
        '--output-dir',
        type=str,
        default='.output',
        help='Output directory for CSV files (default: .output/)'
    )

    parser.add_argument(
        '--log-level',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Logging level (default: INFO)'
    )

    parser.add_argument(
        '--module',
        type=str,
        choices=['compute', 'all'],
        default='compute',
        help='Assessment module to run (default: compute)'
    )

    return parser.parse_args()


if __name__ == "__main__":
    """Main entry point for standalone execution"""
    args = parse_args()

    # Set logging level
    logging.getLogger().setLevel(getattr(logging, args.log_level))

    logger.info("="*70)
    logger.info("DATABRICKS ASSESSMENT")
    logger.info("="*70)

    try:
        # Initialize workspace client
        logger.info("Initializing Databricks WorkspaceClient...")
        workspace_client = WorkspaceClient()

        # Get workspace info
        try:
            workspace_id = workspace_client.get_workspace_id()
            logger.info(f"Connected to workspace ID: {workspace_id}")

        except Exception as e:
            logger.warning(f"Could not get workspace ID: {e}")

        # Create configuration
        config = { 'output_dir': args.output_dir }

        # Initialize runner
        runner = AssessmentRunner(workspace_client=workspace_client, config=config)

        # Run assessment based on module selection
        if args.module == 'compute':
            runner.run_compute_assessment()

        elif args.module == 'all':
            runner.run_all_assessments()

        logger.info("="*70)
        logger.info("ASSESSMENT COMPLETED SUCCESSFULLY")
        logger.info(f"Output files saved to: {args.output_dir}")
        logger.info("="*70)

    except Exception as e:
        logger.error("="*70)
        logger.error("ASSESSMENT FAILED")
        logger.error("="*70)
        logger.error(f"Error: {str(e)}")
        logger.exception("Full traceback:")
