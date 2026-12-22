from gmail_client import get_service, create_draft

service = get_service()
create_draft(service, "wajihtest5@gmail.com", "Test brouillon", "Ceci est un brouillon de test.")
print("Brouillon créé")