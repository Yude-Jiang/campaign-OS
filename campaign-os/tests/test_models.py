from app.models import Campaign, CampaignObjective, Channel, ChannelType, ObjectiveType


def test_campaign_domain_model_can_be_instantiated() -> None:
    campaign = Campaign(
        name="Launch campaign",
        objective=CampaignObjective(type=ObjectiveType.ACQUISITION, name="Acquire users"),
        channels=[Channel(type=ChannelType.EMAIL, name="Lifecycle email")],
    )

    assert campaign.name == "Launch campaign"
    assert campaign.objective is not None
    assert campaign.channels[0].type == ChannelType.EMAIL
