using System;
using System.Net;

public sealed class ServerConfig
{
  public string dcIp { get; set; } = "0.0.0.0";

  public IPAddress GetIpAddress()
  {
    if (!IPAddress.TryParse(dcIp, out IPAddress? ip))
      throw new InvalidOperationException($"IP không hợp lệ:{dcIp}";

    return ip;
  }
    
}
