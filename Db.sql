-- crea_tabella.sql

-- Crea il database se non esiste e lo seleziona
CREATE DATABASE IF NOT EXISTS space_invaders;
USE space_invaders;

-- Crea la tabella scores con id auto-incrementante, player_name e score
CREATE TABLE IF NOT EXISTS scores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    player_name VARCHAR(255) NOT NULL,
    score INT NOT NULL
);
