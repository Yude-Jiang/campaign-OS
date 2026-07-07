from app.models import Campaign, CampaignObjective, Channel, ChannelType, ObjectiveType
from app.models.common import LifecycleStatus
from app.schemas import CampaignCreate, CampaignRead


def test_campaign_create_schema_validates_nested_payload() -> None:
    campaign = CampaignCreate.model_validate(
        {
            "name": "Launch campaign",
            "objective": {"type": "acquisition", "name": "Acquire users"},
            "status": "draft",
            "channels": [{"type": "email", "name": "Lifecycle email"}],
        }
    )

    assert campaign.status == LifecycleStatus.DRAFT
    assert campaign.objective is not None
    assert campaign.objective.name == "Acquire users"
    assert campaign.channels[0].type == "email"


def test_campaign_read_schema_can_validate_domain_model() -> None:
    campaign = Campaign(
        name="Launch campaign",
        objective=CampaignObjective(type=ObjectiveType.ACQUISITION, name="Acquire users"),
        channels=[Channel(type=ChannelType.EMAIL, name="Lifecycle email")],
    )

    schema = CampaignRead.model_validate(campaign)

    assert schema.id == campaign.id.value
    assert schema.name == campaign.name
