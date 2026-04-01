#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BBOT TUI - Константы и справочники
Содержит все статические списки модулей, пресетов и флагов
"""

# ВСЕ МОДУЛИ ОРИГИНАЛЬНОГО BBOT (96 штук)
ALL_MODULES = [
    "affiliates", "ajaxpro", "anubisdb", "apkpure", "asn", "aspnet_bin_exposure", 
    "azure_realm", "azure_tenant", "baddns", "baddns_direct", "baddns_zone", 
    "badsecrets", "bevigil", "bucket_amazon", "bucket_digitalocean", "bucket_file_enum", 
    "bucket_firebase", "bucket_google", "bucket_microsoft", "bufferoverrun", "builtwith", 
    "bypass403", "c99", "censys_dns", "censys_ip", "certspotter", "chaos", 
    "code_repository", "credshed", "crt", "crt_db", "dehashed", "digitorus", "dnsbimi", 
    "dnsbrute", "dnsbrute_mutations", "dnscaa", "dnscommonsrv", "dnsdumpster", "dnstlsrpt", 
    "docker_pull", "dockerhub", "dotnetnuke", "emailformat", "emails", "extractous", 
    "ffuf", "ffuf_shortnames", "filedownload", "fingerprintx", "fullhunt", 
    "generic_ssrf", "git", "git_clone", "gitdumper", "github_codesearch", "github_org", 
    "github_usersearch", "github_workflows", "gitlab_com", "gitlab_onprem", "google_playstore", 
    "gowitness", "graphql_introspection", "hackertarget", "host_header", "httpx", 
    "hunt", "hunterio", "iis_shortnames", "ip2location", "ipneighbor", "ipstack", 
    "jadx", "leakix", "legba", "lightfuzz", "medusa", "myssl", "newsletters", 
    "ntlm", "nuclei", "oauth", "otx", "paramminer_cookies", "paramminer_getparams", 
    "paramminer_headers", "passivetotal", "pgp", "portfilter", "portscan", "postman", 
    "postman_download", "rapiddns", "reflected_parameters", "retirejs", "robots", 
    "securitytrails", "securitytxt", "shodan_dns", "shodan_idb", "sitedossier", 
    "skymem", "smuggler", "social", "sslcert", "subdomaincenter", "subdomainradar", 
    "telerik", "trickest", "trufflehog", "url_manipulation", "urlscan", "vhost", 
    "viewdns", "virustotal", "wafw00f", "wayback", "wpscan"
]

# ВСЕ ПРЕСЕТЫ ОРИГИНАЛЬНОГО BBOT
ALL_PRESETS = [
    "active", "affiliates", "aggressive", "baddns", "cloud-enum", "code-enum", 
    "deadly", "download", "email-enum", "iis-shortnames", "kitchen-sink", 
    "passive", "portscan", "safe", "service-enum", "slow", "social-enum", 
    "subdomain-enum", "subdomain-hijack", "web-basic", "web-paramminer", 
    "web-screenshots", "web-thorough"
]

# ВСЕ ФЛАГИ ОРИГИНАЛЬНОГО BBOT
ALL_FLAGS = [
    "active", "affiliates", "aggressive", "baddns", "cloud-enum", "code-enum", 
    "deadly", "download", "email-enum", "iis-shortnames", "passive", "portscan", 
    "safe", "service-enum", "slow", "social-enum", "subdomain-enum", "subdomain-hijack", 
    "web-basic", "web-paramminer", "web-screenshots", "web-thorough"
]

# CRYPTO-HUNT MODULES - поиск криптоактивов
CRYPTO_HUNT_MODULES = [
    "badsecrets", "blockchain", "ethereum", "bitcoin", "mnemonic",
    "bucket_amazon", "bucket_google", "bucket_microsoft", "bucket_firebase",
    "cloud_enum", "github_codesearch", "git", "trufflehog", "gitdumper",
    "dehashed", "dotnuke", "credshed", "code_repository"
]

# Макросы Crypto-Hunt
CRYPTO_MACROS = {
    "deep_blockchain": ["blockchain", "ethereum", "bitcoin", "mnemonic"],
    "cloud_leak": ["cloud_enum", "bucket_amazon", "bucket_google", "bucket_microsoft", "bucket_firebase"],
    "anti_fraud": [],
    "api_keys": ["badsecrets", "credshed", "code_repository"]
}

# МОДУЛИ ДЛЯ ПОИСКА ЗАБРОШЕННЫХ АКТИВОВ
ASSET_RECON_MODULES = {
    "cloud_storages": [
        "bucket_amazon", "bucket_google", "bucket_azure", "bucket_microsoft",
        "bucket_digitalocean", "bucket_firebase", "bucket_file_enum"
    ],
    "code_leaks": [
        "git", "git_clone", "gitdumper", "github_codesearch", "github_org",
        "trufflehog", "secretdump", "dotnetnuke"
    ],
    "database_leaks": ["dehashed", "credshed", "leakix"],
    "email_creds": ["emailformat", "emails", "hunterio"],
    "api_keys": ["shodan", "censys", "fullhunt", "chaos"],
    "subdomain_takeover": ["subdomain-hijack"]
}

# Ограничения
MAX_LOG_LINES = 5000  # Максимальное количество строк в логе
