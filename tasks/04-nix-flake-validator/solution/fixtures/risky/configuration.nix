# Configuración con hallazgos SIMULADOS. Todos los valores son falsos.
# (Los tokens ghp_/claves privadas se generan en tiempo de test para no
#  disparar el escáner de secretos de scripts/validate_tasks.py.)
{ config, pkgs, ... }:
{
  nixpkgs.config.allowUnfree = true;

  networking.firewall = {
    enable = true;
    allowedTCPPorts = [ 22 80 443 5432 ];
    allowedUDPPorts = [ 51820 ];
    allowedTCPPortRanges = [
      { from = 8000; to = 8100; }
    ];
  };

  services.openssh = {
    enable = true;
    settings.PermitRootLogin = "yes";
    settings.PasswordAuthentication = true;
  };

  services.redis.servers.cache = {
    enable = true;
    bind = "0.0.0.0";
    openFirewall = true;
  };

  services.myapi.listenAddress = "::";

  users.users.root.initialPassword = "hunter2";

  services.myapp.environment.OPENAI_API_KEY = "sk-FAKEfakeFAKEfake0123456789abcdef";
}
