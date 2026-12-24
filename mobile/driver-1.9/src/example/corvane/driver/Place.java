package example.corvane.driver;

import android.content.Context;
import android.location.Location;
import android.location.LocationManager;

/** Where the phone says it is. A hint for the server, not a proof. */
class Place {
    static String here(Context context) {
        try {
            Location l = context.getSystemService(LocationManager.class)
                .getLastKnownLocation(LocationManager.GPS_PROVIDER);
            return l.getLatitude() + "," + l.getLongitude();
        } catch (Exception e) {
            return "";
        }
    }
}
