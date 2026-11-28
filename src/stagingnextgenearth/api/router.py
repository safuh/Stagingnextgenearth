# ruff: noqa: E501, I001
# fmt: off
"""Top-level API router."""

from fastapi import APIRouter

from .auth import router as auth_router
from .onboarding import router as onboarding_router
from .oauth import router as oauth_router
from .employment_applications import router as employment_applications_router
from .climate import router as climate_router
from .climate_public import router as climate_public_router
from .climate_ingestion import router as climate_ingestion_router
from .climate_analysis import router as climate_analysis_router
from .climate_timeseries import router as climate_timeseries_router
from .climate_monthly_anomalies import router as climate_monthly_anomalies_router
from .climate_reporting import router as climate_reporting_router
from .health import router as health_router
from .funding import router as funding_router
from .institutional_partners import router as institutional_partners_router
from .public_content import router as public_content_router
from .learning import public_router as public_learning_router
from .learning import router as learning_router
from .memberships import router as memberships_router
from .organization_people import router as organization_people_router
from .organizations import router as organizations_router
from .odk import router as odk_router
from .odk_connections import router as odk_connections_router
from .partner_reporting import router as partner_reporting_router
from .partner_access_admin import router as partner_access_admin_router
from .partner_governance import router as partner_governance_router
from .programme_deliverables import router as programme_deliverables_router
from .programme_indicators import router as programme_indicators_router
from .programme_operations import router as programme_operations_router
from .programme_participation import router as programme_participation_router
from .programme_planning import router as programme_planning_router
from .programmes import public_router as public_programmes_router
from .programmes import router as programmes_router
from .projects import router as projects_router
from .research import router as research_router
from .research_analysis_runs import router as research_analysis_runs_router
from .research_collaborators import router as research_collaborators_router
from .research_dataset_files import router as research_dataset_files_router
from .research_dataset_manifests import router as research_dataset_manifests_router
from .research_datasets import router as research_datasets_router
from .research_exports import router as research_exports_router
from .research_evidence import router as research_evidence_router
from .research_governance import audit_router as research_governance_audit_router
from .research_governance import router as research_governance_router
from .research_planning import router as research_planning_router
from .research_publications import router as research_publications_router
from .researcher_profiles import directory_router as researcher_profile_directory_router
from .researcher_profiles import router as researcher_profiles_router
from .volunteer_applications import router as volunteer_applications_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(funding_router)
api_router.include_router(auth_router)
api_router.include_router(onboarding_router)
api_router.include_router(oauth_router)
api_router.include_router(organizations_router)
api_router.include_router(organization_people_router)
api_router.include_router(institutional_partners_router)
api_router.include_router(partner_access_admin_router)
api_router.include_router(partner_governance_router)
api_router.include_router(public_content_router)
api_router.include_router(memberships_router)
api_router.include_router(employment_applications_router)
api_router.include_router(volunteer_applications_router)
api_router.include_router(learning_router)
api_router.include_router(public_learning_router)
api_router.include_router(programmes_router)
api_router.include_router(public_programmes_router)
api_router.include_router(programme_deliverables_router)
api_router.include_router(programme_operations_router)
api_router.include_router(programme_participation_router)
api_router.include_router(programme_planning_router)
api_router.include_router(programme_indicators_router)
api_router.include_router(partner_reporting_router)
api_router.include_router(projects_router)
api_router.include_router(research_router)
api_router.include_router(research_analysis_runs_router)
api_router.include_router(researcher_profiles_router)
api_router.include_router(researcher_profile_directory_router)
api_router.include_router(research_collaborators_router)
api_router.include_router(research_governance_router)
api_router.include_router(research_governance_audit_router)
api_router.include_router(research_planning_router)
api_router.include_router(research_publications_router)
api_router.include_router(research_datasets_router)
api_router.include_router(research_dataset_files_router)
api_router.include_router(research_dataset_manifests_router)
api_router.include_router(research_exports_router)
api_router.include_router(research_evidence_router)
api_router.include_router(climate_public_router)
api_router.include_router(climate_router)
api_router.include_router(odk_router)
api_router.include_router(odk_connections_router)
api_router.include_router(climate_ingestion_router)
api_router.include_router(climate_reporting_router)
api_router.include_router(climate_analysis_router)
api_router.include_router(climate_timeseries_router)
api_router.include_router(climate_monthly_anomalies_router)

# fmt: on
