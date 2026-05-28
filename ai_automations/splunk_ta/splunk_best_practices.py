"""
Splunk best practices utility.
"""
def get_best_practices():
    return (
        "Follow Splunk's data onboarding best practices: https://lantern.splunk.com/Splunk_Success_Framework/Increase_Efficiencies/Enhancing_data_management_and_governance/Following_data_onboarding_best_practices\n"
        "- Use sourcetypes correctly\n"
        "- Normalize timestamps\n"
        "- Avoid duplicate data\n"
        "- Use props.conf and transforms.conf for parsing\n"
        "- Document all configurations\n"
        "- Test onboarding with sample data\n"
        "- Use Technology Add-ons (TAs) for modularity\n"
    )
