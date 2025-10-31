IMD_SUBDIVISION_TO_STATE = {
	"Andaman & Nicobar Islands": "Andaman & Nicobar Islands",
	"Arunachal Pradesh": "Arunachal Pradesh",
	"Assam & Meghalaya": "Assam",
	"Naga Mani Mizo Tripura": "Nagaland",
	"Sub-Himalayan West Bengal & Sikkim": "West Bengal",
	"Gangetic West Bengal": "West Bengal",
	"Orissa": "Odisha",
	"Jharkhand": "Jharkhand",
	"Bihar": "Bihar",
	"East Uttar Pradesh": "Uttar Pradesh",
	"West Uttar Pradesh": "Uttar Pradesh",
	"Uttarakhand": "Uttarakhand",
	"Haryana Delhi & Chandigarh": "Haryana",
	"Punjab": "Punjab",
	"Himachal Pradesh": "Himachal Pradesh",
	"Jammu & Kashmir": "Jammu & Kashmir",
	"Rajasthan West": "Rajasthan",
	"Rajasthan East": "Rajasthan",
	"West Madhya Pradesh": "Madhya Pradesh",
	"East Madhya Pradesh": "Madhya Pradesh",
	"Gujarat Region": "Gujarat",
	"Saurashtra & Kutch": "Gujarat",
	"Konkan & Goa": "Goa",
	"Madhya Maharashtra": "Maharashtra",
	"Marathwada": "Maharashtra",
	"Vidarbha": "Maharashtra",
	"Chhattisgarh": "Chhattisgarh",
	"Coastal Andhra Pradesh": "Andhra Pradesh",
	"Telangana": "Telangana",
	"Rayalaseema": "Andhra Pradesh",
	"Tamil Nadu": "Tamil Nadu",
	"Coastal Karnataka": "Karnataka",
	"North Interior Karnataka": "Karnataka",
	"South Interior Karnataka": "Karnataka",
	"Kerala": "Kerala",
	"Lakshadweep": "Lakshadweep",
}

def map_subdivision_to_state(subdivision: str) -> str:
	if subdivision in IMD_SUBDIVISION_TO_STATE:
		return IMD_SUBDIVISION_TO_STATE[subdivision]
	# Fallback: try exact match (for UTs like Andaman already captured)
	return subdivision
