# Configuración limpia: no debe producir ningún hallazgo.
{ config, pkgs, ... }:
{
  networking.hostName = "clean-host";
  networking.firewall.enable = true;
  networking.firewall.allowedTCPPorts = [ ];
  networking.firewall.logRefusedConnections.enable = false;

  # Líneas comentadas que NO deben disparar reglas:
  # networking.firewall.allowedTCPPorts = [ 22 80 ];
  # services.openssh.settings.PermitRootLogin = "yes";
  /* services.redis.servers.main.bind = "0.0.0.0"; */

  services.openssh = {
    enable = true;
    settings = {
      PermitRootLogin = "no";
      PasswordAuthentication = false;
    };
  };

  services.nginx.virtualHosts."local".listen = [ { addr = "127.0.0.1"; port = 8080; } ];

  users.users.alice = {
    isNormalUser = true;
    hashedPassword = "$6$rounds=656000$abcdefgh$notarealhashnotarealhashnotarealhash";
    openssh.authorizedKeys.keys = [ "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIExampleKeyOnly alice@laptop" ];
  };

  services.grafana.settings.security.admin_password = "$__file{/run/secrets/grafana}";
  services.myapp.passwordFile = "/run/secrets/myapp-password";
  services.myapp.apiTokenFile = config.sops.secrets.api.path;
  services.myapp.dbPassword = "${config.sops.placeholder.db}";

  environment.etc."motd".text = ''
    Bienvenido. Este texto contiene # y "comillas" pero no es código.
  '';
}
