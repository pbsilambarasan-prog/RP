
import csv
import sys
from owlready2 import *
import os

# Load existing ontology if present, otherwise create new
owl_path = "nist8259.owl"
if os.path.exists(owl_path):
    onto = get_ontology(f"file://{os.path.abspath(owl_path)}").load()
else:
    onto = get_ontology("http://example.org/onto.owl")
#%%
with onto:

# Define the core class (Stakeholder)
    class Stakeholder(Thing):
        namespace = onto

    # Subclasses of Stakeholder with their respective subclasses if any 
    class Manufacturer(Stakeholder):
        namespace = onto        
    
    class RegulatoryBody(Stakeholder):
        namespace = onto
        
    class Standards(RegulatoryBody):   
        namespace = onto           

    class Organizations(Thing):
        namespace = onto
    class Individuals(Organizations):
        namespace = onto
    class Customer(Organizations):
        namespace = onto

    # Define the Process class as independent
    class Process(Thing):
        namespace = onto
    class CoreBaseline(Process):
        namespace = onto
    class ComplianceCheck(Process): 
        namespace = onto
    class cybersecurityRiskManagementApproaches(Process):
        namespace = onto
    class ConfigurationManagement(Process):
        namespace = onto
    class Updates(Process):
        namespace = onto
    class MinimumSecurityStandards(Process):
        namespace = onto
        
    # Define the Means class as independent
    class Means(Thing):
        namespace = onto  

    #subclasses of Means 
    class IoTDevice(Means):
        namespace = onto
    class IoTPlatform(Means):
        namespace = onto
    class SecureSoftwareArchitecture(Means):
        namespace = onto
    class CybersecurityCapability(Means):
        namespace = onto
    class NonCybersecurityCapability(Means):
        namespace = onto
    class networkInterface(Means):  
        namespace = onto
    class Transducer(Means):
        namespace = onto
    class PatchAvailability (Means):
        namespace = onto
    class SecureDevelopment(Means):
        namespace = onto
    class ConventionalITDevice(Means):
        namespace = onto
    class NonCompliantIoTDevices(Means):
        namespace = onto
        
    # Define relationships   
    class include(ObjectProperty):
        domain = [Process]
        range = [Means]
    class contain(ObjectProperty):
        domain = [Means]
        range = [Process]
    class include(ObjectProperty):
        domain = [Process]
        range = [Process]

    class encompasses(ObjectProperty):
        domain = [CoreBaseline]
        range = [CybersecurityCapability]

    class doesNotInclude(ObjectProperty):
        domain = [CoreBaseline]
        range = [NonCybersecurityCapability]

    class derivedFrom(ObjectProperty):
        domain = [CoreBaseline]
        range = [cybersecurityRiskManagementApproaches]  

    class isResponsibleFor(ObjectProperty):
        domain = [RegulatoryBody]
        range = [ComplianceCheck]

    class developsAndUpdates(ObjectProperty):
        domain = [RegulatoryBody]
        range = [Standards]

    class definesAndUpdates(ObjectProperty):
        domain = [Standards]
        range = [CoreBaseline]    

    class performs(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class shouldImplement(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]  
    class shouldEstablish(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class identify(ObjectProperty):
        domain = [Manufacturer]
        range = [Customer]
    class define(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class determines(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class researches(ObjectProperty):
        domain = [Manufacturer]
        range = [Customer]
    class understands(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]

    class provides(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class plansFor(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class provisions(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class considers(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class developsStrategies(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class decides(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]
    class determinesContent(ObjectProperty):
        domain = [Manufacturer]
        range = [Process]

    class appliesTo(ObjectProperty):
        domain = [Process]
        range = [Means]    
    class performedBy(ObjectProperty):
        domain = [Process]
        range = [Means]     

    # ObjectProperty Relationships
    class canHelpManufacturersIdentify(ObjectProperty):
        domain = [CoreBaseline]
        range = [CybersecurityCapability]

    class willNeed(ObjectProperty):
        domain = [IoTDevice]
        range = [CybersecurityCapability]

    class identifiedCybersecurityCapabilities(DataProperty):
        domain = [CoreBaseline]
        range = [str]  

    class shapedByCustomerRequirements(DataProperty):
        domain = [CybersecurityCapability]
        range = [str]  

    class requiredCybersecurityCapabilities(DataProperty):
        domain = [IoTDevice]
        range = [str]  

    class actionRequiredStatus(DataProperty):
        domain = [Updates]  
        range = [bool]  

    # PLaw ACT 2020 integration		
    # Manufacturers and IoT Devices

    class develop(ObjectProperty):
        domain = [Manufacturer]
        range = [IoTDevice]

    class adhereTo(ObjectProperty):
        domain = [Manufacturer]
        range = [Standards]

    class mustEnsure(ObjectProperty):
        domain = [Manufacturer]
        range = [PatchAvailability]#PatchAvailability 

    class mustDesignFor(ObjectProperty):
        domain = [Manufacturer]
        range = [SecureDevelopment]#SecureDevelopment

    class mustCollaborateWith(ObjectProperty):
        domain = [Manufacturer]
        range = [Organizations] #FederalAgency

    # IoT Devices
    class areDefinedBy(ObjectProperty):
        domain = [IoTDevice]
        range = [Standards] 

    class mustMeet(ObjectProperty):
        domain = [IoTDevice]
        range = [MinimumSecurityStandards]

    class mustComplyWith(ObjectProperty):
        domain = [IoTDevice]
        range = [Standards]

    class have(ObjectProperty):
        domain = [IoTDevice]
        range = [networkInterface]
        
    class have(ObjectProperty):
        domain = [IoTDevice]
        range = [Transducer]

    class differFrom(ObjectProperty):
        domain = [IoTDevice]
        range = [ConventionalITDevice]

    # Regulatory Bodies class develop(ObjectProperty):
    class oversees(ObjectProperty):
        domain = [Organizations]
        range = [Process]

    class develops(ObjectProperty):
        domain = [Standards] #Director of the Institute
        range = [Standards] # Standards and guidelines

    class reviews(ObjectProperty):
        domain = [RegulatoryBody]
        range = [Process]

    class establishes(ObjectProperty):
        domain = [RegulatoryBody]
        range = [Standards]

    class considers(ObjectProperty):
        domain = [Standards]
        range = [Standards]

    class consultsWith(ObjectProperty):
        domain = [Organizations] # 
        range = [Organizations]

    class consultsWith(ObjectProperty):
        domain = [RegulatoryBody] 
        range = [Organizations] # CybersecurityResearchers, IndustryExperts - customers

    class publishes(ObjectProperty):
        domain = [RegulatoryBody]
        range = [Standards]

    class provideAssistanceTo(ObjectProperty):
        domain = [Organizations] # SecretaryOfHomelandSecurity - gov agency under organization
        range = [RegulatoryBody]

    # Customers and Federal Agencies
    class use(ObjectProperty):
        domain = [Organizations] #FederalAgency
        range = [IoTDevice]

    class mustDisclose(ObjectProperty):
        domain = [Organizations]
        range = [Process]#CybersecurityVulnerability 

    class cannotProcure(ObjectProperty):
        domain = [Organizations] #FederalAgency
        range = [Means]#NonCompliantIoTDevices 

    class mustCoordinate(ObjectProperty):
        domain = [Organizations] #FederalAgency
        range = [Process]#DisclosureProcess

    class mustFollow(ObjectProperty):
        domain = [Organizations] #FederalAgency
        range = [Standards] #OMBPolicy
        
    class mustComplyWith (ObjectProperty):
        domain = [Organizations] #FederalAgency
        range = [Standards] #NIST Guidelines

    class mustImplement(ObjectProperty):
        domain = [Organizations] #FederalAgency
        range = [Process] #ConfigurationManagement

    class collaborateWith(ObjectProperty):
        domain = [Organizations] #FederalAgency
        range = [Customer] #Industry, Academia (customers)

    class ownOrControl(ObjectProperty):
        domain = [Organizations] #FederalAgency
        range = [IoTDevice]

    # Miscellaneous
    class grant(ObjectProperty):
        domain = [Standards] #Waiver
        range = [Organizations] #NationalSecurityResearch

    class submitsReportsTo(ObjectProperty):
        domain = [Organizations] #ComptrollerGeneral
        range = [Organizations] #Committees

    class address(ObjectProperty):
        domain = [Organizations] #Committees
        range = [IoTDevice] #IoTEfforts

    class assess(ObjectProperty):
        domain = [RegulatoryBody] #GAO
        range = [Process] #IoTSecurityVulnerabilities

    class submitReport(ObjectProperty):
        domain = [Standards] #GAOReport
        range = [Organizations] #CongressionalCommittees

    class isTaskedToDevelop(ObjectProperty):
        domain = [RegulatoryBody]
        range = [Standards] #Guideline

    class mustAlignWith(ObjectProperty):
        domain = [Standards]
        range = [Standards] # ISOStandard

    class mustReview(ObjectProperty):
        domain = [RegulatoryBody]
        range = [Process] #TimePeriod

    class mustConsider(ObjectProperty):
        domain = [RegulatoryBody]
        range = [Standards] # BestPractice

    class reviews(ObjectProperty):
        domain = [Organizations]  # DirectorOMB
        range = [Standards] #Policy

    class ensuresAlignmentWith(ObjectProperty): 
        domain = [Organizations]  # DirectorOMB
        range = [Standards] #IoTStandard

    class issues(ObjectProperty):
        domain = [Organizations] # DirectorOMB
        range = [Standards] # Policy, Principle

    class ensureConsistencyWith(ObjectProperty):
        domain = [Standards] # Policy, Principle
        range = [Standards] # standards and guidelines
        
    class establishes(ObjectProperty):
        domain = [Organizations] #OMB
        range = [Process]

    class mustReport(ObjectProperty):
        domain = [Customer] # Contractor
        range = [Process] # SecurityVulnerability

    class mustComplyWith(ObjectProperty):
        domain = [Customer] #Contractor
        range = [Standards] # CybersecurityStandard

    class mustAlignWith(ObjectProperty):
        domain = [Customer] #Contractor
        range = [Standards] #FederalRegulation

    class assesses(ObjectProperty):
        domain = [Organizations] # GAO gov agency under organization
        range = [Process] # IoTVulnerability

    class isSubmittedTo(ObjectProperty):
        domain = [Standards] # report under - standard
        range = [Organizations] # committee - gov agency under organization
        
    class receiveReportsFrom(ObjectProperty):	
        domain = [Organizations] # report under - standard
        range = [Organizations] # committee - gov agency under organization
        
    class mustAddress(ObjectProperty):
        domain = [Standards] #FederalAcquisitionRegulation 
        range = [Process] #SecurityVulnerability

    class canBeGrantedFor(ObjectProperty):
        domain = [Standards] #Waiver under standards 
        range = [Process]#NationalSecurity

    class canBeGrantedFor(ObjectProperty):
        domain = [Standards] #Waiver under standards 
        range = [Organizations]#Research - educational_institutions

    class canBeGrantedFor(ObjectProperty):
        domain = [Standards] #Waiver under standards 
        range = [Individuals]#cybersec Researchers

    class review(ObjectProperty):
        domain = [Organizations] # ChiefInformationOfficer - gov agency under organization
        range = [Process] #Compliance

    class passes(ObjectProperty):
        domain = [Organizations] # congress - gov agency under Organizations
        range = [Standards] #Act

    class establishes(ObjectProperty):
        domain = [Standards] #IoTCybersecurityImprovementAct
        range = [Process] #MinimumSecurityStandard ctbersecurity baseline 
        
    class doNotApplyTo(ObjectProperty):
        domain = [Organizations] #OMB Policies
        range = [Means] #National Security Systems 

    # Define Data Properties for Process descriptions 
    class data_property(DataProperty):
        namespace = onto
        domain = [Manufacturer]
        range = [str]

    class data_description(DataProperty):
        namespace = onto
        domain = [Manufacturer]
        range = [str]

    class object_property(DataProperty):
        namespace = onto
        domain = [Manufacturer]
        range = [str]

    class object_description(DataProperty):
        namespace = onto
        domain = [Manufacturer]
        range = [str]

    class policy_description(DataProperty):
        namespace = onto
        domain = [Manufacturer]
        range = [str]

    class status(DataProperty):
        namespace = onto
        domain = [Manufacturer]
        range = [str]
        
    class compliance_report(DataProperty):
        domain = [Manufacturer]
        range = [str]

    class Timestamp(DataProperty):
        namespace = onto
        domain = [Manufacturer]
        range = [str]

    # Define specific properties for concepts
    class expected_use_case(DataProperty):
        domain = [IoTDevice]
        range = [str]

    class vulnerabilities(DataProperty):
        domain = [IoTDevice]
        range = [str]

    class updates(DataProperty):
        domain = [IoTDevice]
        range = [str]

    # Create instances for Stakeholders
manufacturer = Manufacturer("Manufacturer-1")

small_retail_businesses = Organizations("Small_retail_businesses")

hospitals = Organizations("Hospitals")
energy_companies = Organizations("Energy_companies")

national_security_research = Organizations("National_Security_Research")
educational_institutions = Organizations("Educational_Institutions")

government_agencies = Organizations("Government_Agencies")
secretary_HS = Organizations("Secretary_of_Homeland_Security")
compt_USA = Organizations("Comptroller_General_of_the_United_States")
dir_OMB = Organizations("Director_of_the_Office_of_Management_and_Budget")
GAO = Organizations("Government_accountability_office")

CIO = Organizations("chief_information_officer")
congress = Organizations("congress")
congressional_committees = Organizations("congressional_committees")

NIST = RegulatoryBody("National_Institute_of_Standards_and_Technology")
dir_NIST = RegulatoryBody("Director_of_the_National_Institute_of_Standards_and_Technology")

iot_cyber_act_2020 = Standards("Internet_of_Things_Cybersecurity_Improvement_Act_of_2020")
cybersecurity_standards = Standards("Cybersecurity_Standards")
ISO_standards_29147_and_30111 = Standards("ISO_standards_29147_and_30111")
IoT_security_standards_and_guidelines = Standards("IoT_security_standards_and_guidelines")
minimum_security_standards = Standards("Minimum_security_standards")

NIST_IR_8259 = Standards("NIST.IR.8259")
NIST_draft_report = Standards("NIST_draft_report")
NIST_guidelines = Standards("NIST_guidelines")
security_guidelines = Standards("Security_Guidelines")
waivers = Standards("Waivers")

IoT_cybersecurity_improvement_act = Standards("IoT_cybersecurity_improvement_act_of_2020")
act = Standards("Act")
Federal_acquisition_regulation = Standards("Federal_acquisition_regulation")
GAO_report = Standards("GAO_Report")
Federal_regulation = Standards("Federal_regulation")

best_practices = Standards("Best_practices")
report = Standards("Report")
security_vulnerabilities_reporting_guidelines = Standards("security_vulnerabilities_reporting_guidelines")

OMB_policies = Standards("OMB_policies") 

agency_security_policies = Standards("agency_security_policies") 
policies_and_principles = Standards("Policies_and_Principles")

# Create instances of Means

integrator = Means("Integrator")
firewalls = Means("firewalls")
IDSs = Means("IDS")

national_security_systems = Means("National_Security_Systems")

hardware_and_software_resources = SecureSoftwareArchitecture("secure_software_architecture")
secure_software_architecture = SecureSoftwareArchitecture("secure_software_architecture")

non_cybersecurity_capability = NonCybersecurityCapability("non_cybersecurity_device_capabilities_that_support_privacy")
cybersecurity_capability = CybersecurityCapability("Cybersecurity_Capability")

iot_platform = IoTPlatform("IoT_Platform")
iot_device = IoTDevice("IoT_Device")
iot_device_data = IoTDevice("IoT_Device_data")
IoT_efforts = IoTDevice("IoT_Efforts")

transducer = Transducer("sensor_or_actuator")

non_compliant_IoT_devices = NonCompliantIoTDevices("Non_compliant_IoT_devices")
conventional_IT_devices = ConventionalITDevice("Conventional_IT_devices")
secure_development_processes = SecureDevelopment("Secure_development_processes")
patch_availability = PatchAvailability("Patch_availability")

# Create instances of networkInterface

network_interface = networkInterface("Ethernet_LTE_UWB")
wifi = networkInterface("Wi-Fi")
zigbee = networkInterface("ZigBee")
bluetooth = networkInterface("Bluetooth")
  
# Create instances for Processes
configuration_management = ConfigurationManagement("configuration_management")
cybersecurity_configuration_settings = ConfigurationManagement("configuration_management")

compliance = ComplianceCheck("Compliance")
compliance_check = ComplianceCheck("Compliance_check")

iot_device_compliance = ComplianceCheck("IOT_device_compliance")
waiver_review_process = ComplianceCheck("Waiver_review_process")

# core_baseline = Process("CoreBaseline")
core_baseline = CoreBaseline("Core_Baseline")
cyber_security_baseline = CoreBaseline("Cyber_security_baseline")

cybersecurity_risk_management_approaches = cybersecurityRiskManagementApproaches("cybersecurity_risk_management_approaches")
implementation_of_guidelines = cybersecurityRiskManagementApproaches("implementation_of_guidelines")

disclosure_of_vulnerabilities = Process("Disclosure_of_vulnerabilities")
time_period = Process("Time_Period")
business_resources_for_development_and_support = Process("Customer_Support")
customer_support = Process("Customer_support")
third_party_services = Process("Third_party_services")

system_optimization_and_analytics = Process("System_optimization_and_analytics")
operational_assistance_to_agencies = Process("operational_assistance_to_agencies")
# Use unique name for customer to avoid duplicate
customer_org = Organizations("Customer_Org")
third_party_cloud_providers = Process("Third_party_cloud_providers")
device_optimization = Process("Device_optimization")

IoT_security_vulnerabilities = Process("IoT_Security_Vulnerabilities")
IoT_vulnerability = Process("IoT_Vulnerability")

cyber_security_vulnerabilities = Process("Cyber_Security_Vulnerabilities")
security_vulnerabilities = Process("security_vulnerabilities")
national_security = Process("National_security")
network_security_measures = Process("Network_security_measures")

rigorous_testing_protocols = Process("rigorous_testing_protocols")
expected_use_cases = Process("expected_use_cases")

mitigation_of_vulnerabilites = Process("mitigation_of_vulnerabilites")
vulnerability_detection_before_deployment = Process("vulnerability_detection_before_deployment")
firmware_update = Process("best_practices_for_firmware_updates")

what_to_communicate_to_customer = Process("what_to_communicate_to_customer")
customer_cybersecurity_needs_and_goals = Process("customer_cybersecurity_needs_and_goals")

how_to_address_customer_needs_and_goals = Process("customer_cybersecurity_needs_and_goals")
customers_risks = Process("customers_risks")
approaches_for_communicating_to_customers = Process("approaches_for_communicating_to_customers")

communicate_cybersecurity_risks = Process("cybersecurity_risk_management_approaches")
content_and_method_of_communication = Process("cybersecurity_risk_management_approaches")

updates = Updates("Updates-1")
application_of_updates = Updates("application_of_updates ")
updates_notifiation = Updates("updates_notifiation")
software_updates = Updates("software_updates")

manufacturer.data_property = [
    "Activity 1: Identify Customers and Users", 
    "Activity 2: Research Cybersecurity Needs",
    "Activity 3: Address Customer Needs",
    "Activity 4: Plan Support for Customer Needs",
    "Activity 5: Define Communication Approaches",
    "Activity 6: Decide Communication Content"
]

manufacturer.data_description = [
    "Define expected customers and use cases early in the design.",
    "Research customer cybersecurity needs and goals.",
    "Determine how to address customer needs and goals.",    
    "Plan for adequate support of customer needs and goals.",
    "Define approaches for communicating to customers.",
    "Decide what to communicate to customers and how."
]

# NIst8259 
# Add relationships between Stakeholders and Processes
manufacturer.performs.append(configuration_management)
manufacturer.shouldImplement.append(secure_software_architecture)
manufacturer.shouldImplement.append(rigorous_testing_protocols)
manufacturer.shouldImplement.append(network_security_measures)
manufacturer.shouldEstablish.append(secure_development_processes)
manufacturer.identify.append(customer_org)
manufacturer.define.append(expected_use_cases) 
manufacturer.determines.append(how_to_address_customer_needs_and_goals)
manufacturer.researches.append(customer_cybersecurity_needs_and_goals) 
manufacturer.understands.append(customers_risks)
manufacturer.provides.append(cybersecurity_capability) 
manufacturer.plansFor.append(customer_support)
manufacturer.provisions.append(hardware_and_software_resources)
manufacturer.considers.append(business_resources_for_development_and_support)
manufacturer.define.append(approaches_for_communicating_to_customers)
manufacturer.developsStrategies.append(communicate_cybersecurity_risks)
manufacturer.decides.append(what_to_communicate_to_customer)
manufacturer.determinesContent.append(content_and_method_of_communication)

NIST.isResponsibleFor.append(compliance_check)
NIST.developsAndUpdates.append(NIST_IR_8259)
NIST_IR_8259.definesAndUpdates.append(core_baseline)

core_baseline.encompasses.append(cybersecurity_capability)
core_baseline.derivedFrom.append(cybersecurity_risk_management_approaches)

secure_software_architecture.contain.append(mitigation_of_vulnerabilites)

rigorous_testing_protocols.include.append(vulnerability_detection_before_deployment)
secure_development_processes.include.append(firmware_update)
network_security_measures.include.append(firewalls)
network_security_measures.include.append(IDSs)
content_and_method_of_communication.include.append(cybersecurity_risk_management_approaches)

expected_use_cases.appliesTo.append(iot_device)

cybersecurity_capability.appliesTo.append(Means)
cybersecurity_capability.performedBy.append(iot_device)

CoreBaseline.canHelpManufacturersIdentify.append(CybersecurityCapability)

IoTDevice.willNeed.append(CybersecurityCapability)

CoreBaseline.doesNotInclude.append(NonCybersecurityCapability)

# Plaw integration
# Manufacturers
manufacturer.develop.append(iot_device)
manufacturer.adhereTo.append(cybersecurity_standards)
manufacturer.mustDesignFor.append(secure_development_processes)
manufacturer.mustEnsure.append(patch_availability)
manufacturer.mustCollaborateWith.append(government_agencies)

# IoT Devices
iot_device.mustMeet.append(minimum_security_standards)
iot_device.mustComplyWith.append(NIST_guidelines)
iot_device.areDefinedBy.append(NIST_draft_report)
iot_device.have.append(transducer)
iot_device.have.append(network_interface)
iot_device.differFrom.append(conventional_IT_devices)

# Federal Agencies
industry_experts_org = Organizations("Industry_Experts_Org")
government_agencies.ownOrControl.append(iot_device)
government_agencies.use.append(iot_device)
government_agencies.mustComplyWith.append(NIST_guidelines)
government_agencies.cannotProcure.append(non_compliant_IoT_devices)
government_agencies.mustDisclose.append(cyber_security_vulnerabilities)
government_agencies.mustCoordinate.append(disclosure_of_vulnerabilities)
government_agencies.mustFollow.append(OMB_policies) 
government_agencies.collaborateWith.append(industry_experts_org) 
government_agencies.collaborateWith.append(educational_institutions)
government_agencies.mustImplement.append(configuration_management)

# NIST 
NIST.isTaskedToDevelop.append(IoT_security_standards_and_guidelines) 
NIST.publishes.append(security_vulnerabilities_reporting_guidelines)  
NIST_guidelines.mustAlignWith.append(ISO_standards_29147_and_30111)
NIST.mustReview.append(NIST_guidelines) # every 5 years data ppty for standard class
NIST.mustConsider.append(best_practices)

# Director of OMB 
dir_OMB.reviews.append(agency_security_policies)
dir_OMB.ensuresAlignmentWith.append(IoT_security_standards_and_guidelines)
dir_OMB.oversees.append(implementation_of_guidelines) 
dir_OMB.issues.append(policies_and_principles)
policies_and_principles.ensureConsistencyWith.append(IoT_security_standards_and_guidelines)
OMB_policies.doNotApplyTo.append(national_security_systems)
dir_OMB.establishes.append(waiver_review_process)

# Director of the Institute 
dir_NIST.develops.append(IoT_security_standards_and_guidelines)
dir_NIST.considers.append(best_practices)

# National Institute of Standards and Technology
NIST.develops.append(IoT_security_standards_and_guidelines)

# Secretary of Homeland Security 
secretary_HS.provides.append(operational_assistance_to_agencies)
secretary_HS.consultsWith.append(dir_OMB)

# Contractors 

contractors = Organizations("Contractors")
contractors.mustReport.append(security_vulnerabilities)
contractors.mustComplyWith.append(NIST_guidelines)
contractors.mustAlignWith.append(Federal_acquisition_regulation)

# GAO and Committees
GAO.assesses.append(IoT_security_vulnerabilities)
GAO_report.isSubmittedTo.append(congressional_committees)
congressional_committees.receiveReportsFrom.append(compt_USA)
congressional_committees.address.append(IoT_efforts)

# Federal Acquisition Regulation
Federal_acquisition_regulation.mustAddress.append(security_vulnerabilities)

# Comptroller General
compt_USA.submitsReportsTo.append(congressional_committees)

# Miscellaneous 
cybersecurity_researchers_ind = Individuals("Cybersecurity_Researchers_Ind")
cybersecurity_standards = Standards("Cybersecurity_Standards")
industry_standards = Standards("Industry_Standards")
dir_NIST.consultsWith.append(cybersecurity_researchers_ind)
dir_NIST.consultsWith.append(industry_experts_org)
waivers.canBeGrantedFor.append(national_security_research)
waivers.canBeGrantedFor.append(educational_institutions)
waivers.canBeGrantedFor.append(cybersecurity_researchers_ind)
CIO.review.append(iot_device_compliance)
congress.passes.append(IoT_cybersecurity_improvement_act)
IoT_cybersecurity_improvement_act.establishes.append(minimum_security_standards)

# Save ontology

# --- Add Manufacturer instances from exported_manufacturers_cleaned.csv ---

# --- Semantic Matching: NIST and PLaw ---

# --- Semantic Matching: NIST only ---
class Matching(Thing):
    namespace = onto
class NIST(Matching):
    namespace = onto

import concurrent.futures

import glob
import re

def parse_rule(line):
    parts = line.strip().split('.')
    if len(parts) == 3:
        return tuple(parts)
    return None

def semantic_match(entity, relationship, rule_entity, rule_rel):
    return (entity.lower() == rule_entity.lower() or rule_entity.lower() in entity.lower()) and \
           (relationship.lower() == rule_rel.lower() or rule_rel.lower() in relationship.lower())

def add_nist_instance(company_name, policy_sentence, file_name):
    # Add instance under NIST class, named after the file, with annotation
    match_name = f"{file_name}_nist_{abs(hash(policy_sentence))}"
    if onto.search_one(type=NIST, name=match_name):
        return
    match_inst = NIST(match_name)
    match_inst.policy_sentence = [policy_sentence]
    # Link to Manufacturer if exists
    mfg = onto.search_one(type=onto.Manufacturer, name=company_name)
    if mfg:
        if hasattr(mfg, 'has_match'):
            mfg.has_match.append(match_inst)
        else:
            mfg.has_match = [match_inst]

# Read NIST rules
with open("nist_rules.txt", encoding="utf-8") as f:
    nist_rules = [parse_rule(line) for line in f if parse_rule(line)]

# For each company file
def process_company_file(csv_file):
    file_name = os.path.splitext(os.path.basename(csv_file))[0]
    with open(csv_file, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            company = row.get("company_name", "").strip()
            policy_sentence = row.get("policy_sentence", "").strip()
            entity = row.get("entity", "").strip()
            rel = row.get("relationship", "").strip()
            if not company or not policy_sentence or not entity or not rel:
                continue
            rel_match = re.findall(r'\[([^\[]+)\]', rel)
            if rel_match:
                rel_parts = rel_match[0].split('→')
                if len(rel_parts) == 3:
                    ent, rel_type, target = [x.strip() for x in rel_parts]
                else:
                    rel_type = rel
            else:
                rel_type = rel
            for rule in nist_rules:
                _, rule_entity, rule_rel = rule
                if semantic_match(entity, rel_type, rule_entity, rule_rel):
                    add_nist_instance(company, policy_sentence, file_name)

company_files = glob.glob("company_list/*.csv")
with concurrent.futures.ThreadPoolExecutor() as executor:
    list(executor.map(process_company_file, company_files))

import glob
import re

def parse_rule(line):
    # e.g. manufacturer.performs.configuration_management
    parts = line.strip().split('.')
    if len(parts) == 3:
        return tuple(parts)
    return None

def semantic_match(entity, relationship, rule_entity, rule_rel):
    # Simple semantic match: direct string match or substring
    return (entity.lower() == rule_entity.lower() or rule_entity.lower() in entity.lower()) and \
           (relationship.lower() == rule_rel.lower() or rule_rel.lower() in relationship.lower())

def add_matching_instance(company_name, policy_sentence, rule, subclass):
    # Add instance under Manufacturer, subclass (NIST/PLaw), with annotation
    mfg = onto.search_one(type=onto.Manufacturer, name=company_name)
    if not mfg:
        return
    # Check if this match already exists
    match_name = f"{company_name}_match_{abs(hash(policy_sentence))}"
    if onto.search_one(type=subclass, name=match_name):
        return
    match_inst = subclass(match_name)
    match_inst.policy_sentence = [policy_sentence]
    # Only append, do not overwrite existing has_match
    if hasattr(mfg, 'has_match'):
        mfg.has_match.append(match_inst)
    else:
        mfg.has_match = [match_inst]

# Add has_match property to Manufacturer if not present
if not hasattr(onto.Manufacturer, 'has_match'):
    class has_match(ObjectProperty):
        namespace = onto
        domain = [onto.Manufacturer]
        range = [Matching]

# Read NIST rules
with open("nist_rules.txt", encoding="utf-8") as f:
    nist_rules = [parse_rule(line) for line in f if parse_rule(line)]
# Read PLaw rules
with open("plaw_rules.txt", encoding="utf-8") as f:
    plaw_rules = [parse_rule(line) for line in f if parse_rule(line)]

# For each company file
for csv_file in glob.glob("company_list/*.csv"):
    with open(csv_file, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            company = row.get("company_name", "").strip()
            policy_sentence = row.get("policy_sentence", "").strip()
            entity = row.get("entity", "").strip()
            rel = row.get("relationship", "").strip()
            if not company or not policy_sentence or not entity or not rel:
                continue
            # Extract relationship type from [entity → rel → target]
            rel_match = re.findall(r'\[([^\[]+)\]', rel)
            if rel_match:
                rel_parts = rel_match[0].split('→')
                if len(rel_parts) == 3:
                    ent, rel_type, target = [x.strip() for x in rel_parts]
                else:
                    rel_type = rel
            else:
                rel_type = rel
            # NIST matching
            for rule in nist_rules:
                _, rule_entity, rule_rel = rule
                if semantic_match(entity, rel_type, rule_entity, rule_rel):
                    add_matching_instance(company, policy_sentence, rule, NIST)
            # PLaw matching

import csv
import sys
csv.field_size_limit(sys.maxsize)
csv_path = "exported_manufacturers_cleaned.csv"
existing_manufacturers = set(ind.name for ind in onto.Manufacturer.instances())

with open(csv_path, encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        name = row.get("company_name", "").strip()
        desc = row.get("policy_description", "").strip()
        if not name:
            continue  # skip blank company names
        if name in existing_manufacturers:
            continue  # do not modify existing Manufacturer instances
        m = onto.Manufacturer(name)
        if desc:
            m.policy_description.append(desc)

onto.save(file="nist8259.owl", format="rdfxml")