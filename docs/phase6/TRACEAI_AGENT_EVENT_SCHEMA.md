# TRACEAI — schéma d’événement agent (Phase 6)

Chaque entrée JSON comprend `event_id` (UUID), `timestamp` (ISO-8601 UTC), `session_id`, `agent_id`, `event_type`, `previous_event_hash` (null au premier), `status`, `payload` et `event_hash` (SHA-256 de tous les champs précédents en JSON canonique UTF-8, clés triées, séparateurs compacts).

Les types de démonstration sont `instruction_received`, `agent_identified`, `model_identified`, `permission_check`, `tool_call`, `tool_result`, `tool_unavailable`, `execution_interrupted` et `final_action`. Les résultats d’outil bruts ne sont pas enregistrés : un hash du résultat est conservé. Les arguments sont limités aux noms de fichiers contrôlés et constantes de calcul. Ne pas passer de secret, donnée personnelle ou texte non nécessaire.

Le format est un contrat expérimental versionné `0.1.0`, sans JSON Schema formel ni signature. UTC indique l’horloge système de ce processus, pas une heure certifiée. Les UUID réduisent le risque de collision mais ne prouvent pas l’unicité globale.
