namespace UdmServer; 

internal static class quit 
{
   public static bool xacNhan(string? command) 
   { 
     if (command == null) 
     {
       return false;
     }

     string kq = command.Trim().ToUpperInvariant();
     return kq = "QUIT";
   }
   public static string kqct();
   {
     return "BYE";
   }
}
